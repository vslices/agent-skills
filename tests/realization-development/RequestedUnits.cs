using LanguageExt;
using LanguageExt.Common;
using VSlices.Spaces;
using VSlices.Spaces.Traits;

namespace DocumentaryDevelopment.Spaces.Definitions;

// Realizes the documented intrinsic range and value equality.
public sealed record RequestedUnits :
    DiscreteSpace<RequestedUnits>, Transformable<RequestedUnits.Input, RequestedUnits>
{
    public readonly record struct Input(int Value);
    private RequestedUnits(int value) => Value = value;
    public int Value { get; }

    public static Fin<RequestedUnits> Transform(Input input) =>
        input.Value is >= 1 and <= 100
            ? Fin.Succ(new RequestedUnits(input.Value))
            : Fin.Fail<RequestedUnits>(Error.New("Requested units must be between 1 and 100."));
}
