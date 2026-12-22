using LanguageExt;
using VSlices.Work.Algebra;

namespace CapabilityDevelopment.Work;

// Synthetic fixture point, not a new Framework Space.
public sealed record Entry(Guid Id, string Text);
public interface EntryIdSource { IO<Guid> Next(); }
public sealed record EntryAlgebra(PointReader<Entry, Guid> Reader, PointWriter<Entry> Writer, EntryIdSource Ids)
    : HasPointReader<Entry, Guid>, HasPointWriter<Entry>;
