using System.Runtime.CompilerServices;
using LanguageExt;
using DocumentaryDevelopment.Spaces.Definitions;
using VSlices.Work;

namespace DocumentaryDevelopment.Work.Features;

// Work observes availability, without assuming reservation or durability.
public sealed class AssessRequest :
    Feature<AssessRequest, AssessRequest.Algebra, AssessRequest.Request, AssessRequest.Response>
{
    public interface Algebra
    {
        IO<int> ReadAvailableUnits();
    }

    public sealed record Request(RequestedUnits Units);
    public sealed record Response
    {
        private Response(bool accepted) => Accepted = accepted;
        public bool Accepted { get; }
    }

    [UnsafeAccessor(UnsafeAccessorKind.Constructor)]
    private static extern Response NewResponse(bool accepted);

    public static Eff<Algebra, Response> Get(Request request) =>
        Eff<Algebra, Response>.LiftIO(algebra =>
            algebra.ReadAvailableUnits().Map(available => NewResponse(request.Units.Value <= available)));
}
