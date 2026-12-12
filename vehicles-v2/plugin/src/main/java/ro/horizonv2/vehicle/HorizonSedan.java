package ro.horizonv2.vehicle;

import java.util.UUID;

import org.bukkit.entity.Interaction;
import org.bukkit.entity.ItemDisplay;
import org.bukkit.entity.Pig;

/**
 * Runtime state of one spawned sedan. The car is:
 *   - one Interaction entity as the anchor/hitbox (carries the Pig seat + passengers),
 *   - one invisible Pig as the seat mount (vanilla riding pipeline gives us all input/dismount UX for free),
 *   - visuals provided by a {@link SedanBackend}: either ItemDisplays (display mode,
 *     one body + four wheels) or a BetterModel tracker bound to the seat (bettermodel mode,
 *     in which case all ItemDisplay fields stay null).
 * Everything is teleported/synced together with the anchor.
 */
public final class HorizonSedan {
    public final UUID id;
    public final Interaction anchor;
    public final Pig seat;
    public ItemDisplay body;               // null in BetterModel mode
    public ItemDisplay wheelFrontLeft;     // null in BetterModel mode
    public ItemDisplay wheelFrontRight;    // null in BetterModel mode
    public ItemDisplay wheelRearLeft;      // null in BetterModel mode
    public ItemDisplay wheelRearRight;     // null in BetterModel mode
    public final UUID owner;

    public double speed;          // blocks per second, signed
    public float yawDegrees;      // vehicle heading
    public float wheelSpin;       // radians, accumulates with distance travelled
    public float steerRadians;    // front-wheel steering angle (radians)
    public String renderer = "display";  // which SedanBackend produced this car
    public boolean removed;

    public HorizonSedan(UUID id, Interaction anchor, Pig seat, ItemDisplay body,
                        ItemDisplay wheelFrontLeft, ItemDisplay wheelFrontRight,
                        ItemDisplay wheelRearLeft, ItemDisplay wheelRearRight,
                        UUID owner) {
        this.id = id;
        this.anchor = anchor;
        this.seat = seat;
        this.body = body;
        this.wheelFrontLeft = wheelFrontLeft;
        this.wheelFrontRight = wheelFrontRight;
        this.wheelRearLeft = wheelRearLeft;
        this.wheelRearRight = wheelRearRight;
        this.owner = owner;
    }
}
