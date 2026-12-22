using System.Text.Json;
using LanguageExt;
using LanguageExt.Common;
using DocumentaryDevelopment.Spaces.Definitions;
using DocumentaryDevelopment.Work.Features;
using VSlices.Spaces.Laws;
using VSlices.Work.Laws;

static void Check(bool condition, string label)
{
    if (!condition) throw new InvalidOperationException(label);
    Console.WriteLine("PASS " + label);
}

using var input = JsonDocument.Parse(File.ReadAllText(args[0]));
var records = input.RootElement;
JsonElement Root(string kind) =>
    records.GetProperty(kind).GetProperty("fragment").GetProperty("structured")
        .GetProperty("entries")[0].GetProperty("value");
JsonElement Value(string kind)
{
    var root = Root(kind);
    var current = root.GetProperty("currentInterpretationId").GetString();
    return root.GetProperty("interpretations").EnumerateArray()
        .Single(i => i.GetProperty("id").GetString() == current).GetProperty("value");
}
Check(Value("space").GetProperty("limits")[0].GetString() == "Integer from 1 through 100 inclusive",
    "documented intrinsic range");
Check(Value("feature").GetProperty("conditions")[0].GetString() == "Accept exactly when requested units do not exceed observed availability",
    "documented contextual condition");
Check(Value("capability").GetProperty("operations")[0].GetString() == "Read current available units once; read failure propagates",
    "documented capability contract");
var spaces = SpaceModelingLaws.InspectDefinitions(typeof(RequestedUnits).Assembly, typeof(RequestedUnits).Namespace!);
Check(spaces.Count == 0, "SpaceModelingLaws: " + string.Join("; ", spaces));
var features = FeatureModelingLaws.InspectDefinitions(typeof(AssessRequest).Assembly, typeof(AssessRequest).Namespace!);
Check(features.Count == 0, "FeatureModelingLaws: " + string.Join("; ", features));
for (int value = -1; value <= 102; value++)
{
    var result = RequestedUnits.Transform(new(value));
    if (value is >= 1 and <= 100)
        Check(result.ThrowIfFail().Value == value, $"accept {value}");
    else
        Check(result.Match(Succ: _ => false, Fail: _ => true), $"reject {value}");
}
var one = RequestedUnits.Transform(new(1)).ThrowIfFail();
var otherOne = RequestedUnits.Transform(new(1)).ThrowIfFail();
var two = RequestedUnits.Transform(new(2)).ThrowIfFail();
Check(DiscreteSpaceSemanticLaws.Verify(one, otherOne, two).Count == 0, "DiscreteSpaceSemanticLaws");
Check(one == otherOne && one != two, "value equality");
foreach (var (quantity, available, accepted) in new[] { (1,0,false), (1,1,true), (50,49,false), (50,50,true), (50,51,true), (100,100,true) })
{
    var runtime = new Availability(available);
    var request = new AssessRequest.Request(RequestedUnits.Transform(new(quantity)).ThrowIfFail());
    var effect = AssessRequest.Get(request);
    Check(runtime.Calls == 0, "no effect before execution");
    var result = await effect.RunIO(runtime).RunAsync();
    Check(result.Accepted == accepted && runtime.Calls == 1, $"context {quantity}/{available}");
}
var failed = new Availability(10, true);
bool propagated = false;
try
{
    await AssessRequest.Get(new(one)).RunIO(failed).RunAsync();
}
catch (Exception e)
{
    propagated = e.ToString().Contains("availability unavailable");
}
Check(propagated && failed.Calls == 1, "read failure propagated without successful response");

// Same Work contract, two Grounding realizations. The file is an observed
// quantity, not a reservation ledger or a durability guarantee.
var directory = Path.Combine(Path.GetTempPath(), Guid.NewGuid().ToString("N"));
Directory.CreateDirectory(directory);
try
{
    var file = Path.Combine(directory, "availability.txt");
    File.WriteAllText(file, "2");
    var provider = new FileAvailability(file);
    var effect = AssessRequest.Get(new(two));
    Check(provider.Calls == 0, "file provider deferred");
    Check((await effect.RunIO(provider).RunAsync()).Accepted && provider.Calls == 1,
        "file provider satisfies same contextual condition");
    File.WriteAllText(file, "1");
    Check(!(await effect.RunIO(provider).RunAsync()).Accepted && provider.Calls == 2,
        "file provider observes changed availability without reservation");
    Check(File.ReadAllText(file) == "1", "assessment does not mutate provider state");
    File.WriteAllText(file, "-1");
    bool rejected = false;
    try { await effect.RunIO(provider).RunAsync(); }
    catch (Exception e) { rejected = e.ToString().Contains("invalid availability"); }
    Check(rejected && provider.Calls == 3, "negative provider value rejected");
    File.Delete(file);
    bool missing = false;
    try { await effect.RunIO(provider).RunAsync(); }
    catch (Exception e) { missing = e.ToString().Contains("availability unavailable"); }
    Check(missing && provider.Calls == 4, "missing source propagates failure");
}
finally { Directory.Delete(directory, true); }

sealed class Availability(int available, bool fail = false) : AssessRequest.Algebra
{
    public int Calls { get; private set; }
    public IO<int> ReadAvailableUnits() => IO.lift(() =>
    {
        Calls++;
        if (fail) throw new InvalidOperationException("availability unavailable");
        return available;
    });
}

sealed class FileAvailability(string path) : AssessRequest.Algebra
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
