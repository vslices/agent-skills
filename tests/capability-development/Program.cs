using CapabilityDevelopment.Work;
using CapabilityDevelopment.Grounding;
using LanguageExt;
using VSlices.Work.Algebra;

var directory = Path.Combine(Path.GetTempPath(), "capability-" + Guid.NewGuid().ToString("N"));
try
{
    // Hosting selects concrete providers; Work consumes the same contracts.
    var memory = new MemoryEntries();
    var file = new FileEntries(directory);
    var ids = new GuidEntryIds();
    foreach (var algebra in new[] { new EntryAlgebra(memory, memory, ids), new EntryAlgebra(file, file, ids) })
    {
        var id = await algebra.Ids.Next().RunAsync();
        var entry = new Entry(id, "example");
        await algebra.Writer.Write(entry).RunAsync();
        var observed = await algebra.Reader.Read(id).RunAsync();
        if (observed != entry) throw new InvalidOperationException("Roundtrip failed");
        Console.WriteLine("PASS " + algebra.Reader.GetType().Name);
    }
}
finally { if (Directory.Exists(directory)) Directory.Delete(directory, true); }
