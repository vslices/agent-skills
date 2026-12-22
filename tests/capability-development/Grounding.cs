using System.Collections.Concurrent;
using System.Text.Json;
using LanguageExt;
using VSlices.Work.Algebra;
using CapabilityDevelopment.Work;
using static LanguageExt.Prelude;

namespace CapabilityDevelopment.Grounding;

public sealed class MemoryEntries : PointReader<Entry, Guid>, PointWriter<Entry>
{
    private readonly ConcurrentDictionary<Guid, Entry> entries = new();
    public OptionT<IO, Entry> ReadOrDefault(Guid id) =>
        OptionT.lift<IO, Entry>(IO.lift(() => entries.TryGetValue(id, out var entry) ? Some(entry) : Option<Entry>.None));
    public IO<Unit> Write(Entry entry) => IO.lift(() => { entries[entry.Id] = entry; return unit; });
}

// Single-writer fixture. No crash-atomicity, concurrent-writer or power-loss guarantee.
public sealed class FileEntries(string directory) : PointReader<Entry, Guid>, PointWriter<Entry>
{
    private string PathFor(Guid id) => Path.Combine(directory, id.ToString("N") + ".json");
    public OptionT<IO, Entry> ReadOrDefault(Guid id) =>
        OptionT.lift<IO, Entry>(IO.lift(() =>
        {
            string text;
            try { text = File.ReadAllText(PathFor(id)); }
            catch (FileNotFoundException) { return Option<Entry>.None; }
            catch (DirectoryNotFoundException) { return Option<Entry>.None; }
            var entry = JsonSerializer.Deserialize<Entry>(text);
            if (entry is null || entry.Id != id || entry.Text is null)
                throw new InvalidDataException("Invalid stored entry");
            return Some(entry);
        }));
    public IO<Unit> Write(Entry entry) => IO.lift(() =>
    {
        Directory.CreateDirectory(directory);
        File.WriteAllText(PathFor(entry.Id), JsonSerializer.Serialize(entry));
        return unit;
    });
}

public sealed class GuidEntryIds : EntryIdSource
{
    public IO<Guid> Next() => IO.lift(Guid.NewGuid);
}
