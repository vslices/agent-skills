using CapabilityDevelopment.Work;
using CapabilityDevelopment.Grounding;
using LanguageExt;
using VSlices.Work.Algebra;
using System.Diagnostics;

static void Check(bool condition, string label)
{
    if (!condition) throw new InvalidOperationException(label);
    Console.WriteLine("PASS " + label);
}
static async Task Fails(Func<Task> action, string label)
{
    bool failed = false;
    try { await action(); } catch { failed = true; }
    Check(failed, label);
}
var fixedId = Guid.Parse("aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee");
if (args.Length == 2)
{
    var provider = new FileEntries(args[1]);
    if (args[0] == "write") await provider.Write(new Entry(fixedId, "restart")).RunAsync();
    else if (args[0] == "read") Check(await provider.Read(fixedId).RunAsync() == new Entry(fixedId, "restart"), "independent process read");
    else throw new ArgumentException("Unknown mode");
    return;
}
var directory = Path.Combine(Path.GetTempPath(), "capability-" + Guid.NewGuid().ToString("N"));
try
{
    var memory = new MemoryEntries();
    var file = new FileEntries(directory);
    var ids = new GuidEntryIds();
    var generated = new System.Collections.Generic.HashSet<Guid>();
    for (int i = 0; i < 32; i++) Check(generated.Add(await ids.Next().RunAsync()), "sample distinct identifier " + i);
    foreach (var algebra in new[] { new EntryAlgebra(memory, memory, ids), new EntryAlgebra(file, file, ids) })
    {
        var label = algebra.Reader.GetType().Name;
        var id = await algebra.Ids.Next().RunAsync();
        var entry = new Entry(id, "example");
        var write = algebra.Writer.Write(entry);
        Check((await algebra.Reader.ReadOrDefault(id).Run().As().RunAsync()).IsNone, label + " deferred write and missing");
        await Fails(async () => { await algebra.Reader.Read(id).RunAsync(); }, label + " required missing fails");
        await write.RunAsync();
        Check(await algebra.Reader.Read(id).RunAsync() == entry, label + " roundtrip");
        var read = algebra.Reader.Read(id);
        var updated = entry with { Text = "updated" };
        await algebra.Writer.Write(updated).RunAsync();
        Check(await read.RunAsync() == updated, label + " deferred read and replacement");
        var recreated = label == nameof(MemoryEntries) ? (PointReader<Entry, Guid>)new MemoryEntries() : new FileEntries(directory);
        var observed = await recreated.ReadOrDefault(id).Run().As().RunAsync();
        Check(label == nameof(MemoryEntries) ? observed.IsNone : observed.Match(Some: e => e == updated, None: () => false), label + " recreation scope");
    }
    var corruptId = Guid.NewGuid();
    File.WriteAllText(Path.Combine(directory, corruptId.ToString("N") + ".json"), "{invalid");
    await Fails(async () => { await file.ReadOrDefault(corruptId).Run().As().RunAsync(); }, "corrupt content fails rather than None");
    var blocked = Path.Combine(directory, "blocked");
    File.WriteAllText(blocked, "not a directory");
    await Fails(async () => { await new FileEntries(blocked).Write(new Entry(Guid.NewGuid(), "x")).RunAsync(); }, "write failure propagates");
    foreach (var mode in new[] { "write", "read" })
    {
        var start = new ProcessStartInfo("dotnet") { UseShellExecute = false };
        start.ArgumentList.Add(typeof(Entry).Assembly.Location);
        start.ArgumentList.Add(mode);
        start.ArgumentList.Add(directory);
        using var child = Process.Start(start) ?? throw new InvalidOperationException("Cannot start child");
        await child.WaitForExitAsync();
        Check(child.ExitCode == 0, "independent process " + mode);
    }
}
finally { if (Directory.Exists(directory)) Directory.Delete(directory, true); }
