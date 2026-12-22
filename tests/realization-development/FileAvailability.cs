using LanguageExt;
using DocumentaryDevelopment.Work.Features;

namespace DocumentaryDevelopment.Grounding;

public sealed class FileAvailability(string path) : AssessRequest.Algebra
{
    public int Calls { get; private set; }
    public IO<int> ReadAvailableUnits() => IO.lift(() =>
    {
        Calls++;
        string text;
        try { text = File.ReadAllText(path); }
        catch (IOException e) { throw new InvalidOperationException("availability unavailable", e); }
        if (!int.TryParse(text, out var value) || value < 0)
            throw new InvalidOperationException("invalid availability");
        return value;
    });
}
