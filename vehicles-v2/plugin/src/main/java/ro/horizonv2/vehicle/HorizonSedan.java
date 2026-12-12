package ro.horizonv2.vehicle;

import java.util.UUID;

import org.bukkit.entity.Interaction;
import org.bukkit.entity.ItemDisplay;
import org.bukkit.entity.Pig;

/**
 * Runtime state of one spawned sedan. The car is:
 *   - one Interaction entity as the anchor/hitbox (carries the Pig seat + passengers),
 *   - one invisible Pig as the seat mount (vanilla riding pipeline gives us all input/dismount UX for free),
 *   - one ItemDisplay for the body, four ItemDisplays for the wheels.
 * Everything is teleported together; wheels get a local spin rotation via transformation.
 */
public final class HorizonSedan {
    public final UUID id;
    public final Interaction anchor;
    public final Pig seat;
    public final ItemDisplay body;
    public final ItemDisplay wheelFrontLeft;
    public final ItemDisplay wheelFrontRight;
    public final ItemDisplay wheelRearLeft;
    public final ItemDisplay wheelRearRight;
    public final UUID owner;

    public double speed;          // blocks per second, signed
    public float yawDegrees;      // vehicle heading
    public float wheelSpin;       // radians, accumulates with distance travelled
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
