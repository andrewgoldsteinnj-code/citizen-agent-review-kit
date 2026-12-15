# Decisions

## D1: three properties decide the tier (Dec 15)
Private data, outside input and an outward action. Together they let an attacker steer an agent to leak or act. It is a rule of thumb, labeled as one. It is simple enough for a builder to understand and a reviewer to check in a minute.

## D2: all three with no approval means redesign (Dec 15)
Controls cannot make that combination safe enough for a citizen-built agent. The fix is to remove a property or add approval, so the verdict says that instead of listing controls.

## D3: approval is read from the intake, not claimed (Dec 15)
C-04 counts only if the intake says there is approval and an outward action. A builder cannot list C-04 to move out of tier 3.

## D4: higher tiers require everything lower tiers do (Dec 15)
A test checks the sets are nested, so moving up a tier never drops a control.

## D5: no framework citations (Dec 15)
NIST and similar sites were not reachable when this was built. Nothing is cited rather than cite from memory.
