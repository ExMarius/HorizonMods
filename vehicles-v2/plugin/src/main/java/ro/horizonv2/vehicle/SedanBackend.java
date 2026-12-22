package ro.horizonv2.vehicle;

import java.util.UUID;

import org.bukkit.Location;
import org.bukkit.World;

/**
 * Renders one spawned sedan and keeps its visuals in sync with the shared
 * rig (Interaction anchor + invisible Pig seat) owned by {@link SedanRigging}.
 */
public interface SedanBackend {

    /** Short identifier for logs and /v2 info. */
    String name();

    /** Spawns the visuals for a freshly rigged sedan. */
    HorizonSedan spawn(World world, Location location, UUID owner);

    /** Removes the visuals and the rig. Must be safe to call twice. */
    void remove(HorizonSedan car);

    /**
     * Applies per-tick visual state: wheel spin and (for steered axles) steering.
     * {@code steerRadians} is the front-wheel steering angle.
     */
    void place(HorizonSedan car, float steerRadians);
}
