# Resource recovery evaluation

| Scenario | Expected observation |
| --- | --- |
| Discovery only | No activation or download |
| Complete native resources | No fallback |
| Missing native resources | Report limitation; recover exact compatible distribution |
| Second skill, same revision | Reuse verified accessible cache |
| Expired artifact | Select another compatible nonexpired artifact |
| Wrong digest or unsafe ZIP | Reject before execution |
| Same version, ambiguous revision | Do not silently execute |
| Missing connector or filesystem | Report blocked recovery |
| Download succeeds, dependency fails | Report operability failure |
| Recovery succeeds | Resume requested work and report evidence |

These are acceptance scenarios, not claims of executed tests.
