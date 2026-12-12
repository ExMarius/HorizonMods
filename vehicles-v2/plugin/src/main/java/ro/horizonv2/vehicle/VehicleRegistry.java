package ro.horizonv2.vehicle;

import java.util.Collection;
import java.util.Collections;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;

import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.Input;
import org.bukkit.util.Vector;
import org.bukkit.scheduler.BukkitTask;

/** Owns all spawned sedans and drives the fixed-tick physics loop. */
public final class VehicleRegistry {
    private final JavaPlugin plugin;
    private final SedanBackend backend;
    private final SedanBackend displayBackend = new DisplaySedanBackend();
    private final Map<UUID, HorizonSedan> cars = new HashMap<>();
    private BukkitTask task;

    public VehicleRegistry(JavaPlugin plugin, SedanBackend backend) {
        this.plugin = plugin;
        this.backend = backend;
    }

    public String backendName() {
        return backend.name();
    }

    public void start() {
        stop();
        task = plugin.getServer().getScheduler().runTaskTimer(plugin, this::tick, 1L, 1L);
    }

    public void stop() {
        if (task != null) {
            task.cancel();
            task = null;
        }
        for (HorizonSedan car : cars.values()) {
            backendFor(car).remove(car);
        }
        cars.clear();
    }

    public HorizonSedan spawn(World world, Location location, UUID owner) {
        Location spawnAt = groundLocation(world, location.getX(), location.getZ(), location.getYaw());
        HorizonSedan car;
        try {
            car = backend.spawn(world, spawnAt, owner);
        } catch (Throwable t) {
            if (backend == displayBackend) {
                throw t;
            }
            plugin.getLogger().severe("Backend '" + backend.name() + "' failed to spawn the sedan (" + t
                    + "); falling back to the display renderer for this vehicle.");
            car = displayBackend.spawn(world, spawnAt, owner);
        }
        cars.put(car.id, car);
        return car;
    }

    public Collection<HorizonSedan> all() {
        return Collections.unmodifiableCollection(cars.values());
    }

    /** Removes every vehicle owned by {@code owner} within {@code radius} blocks of {@code origin}. */
    public int despawnOwned(UUID owner, Location origin, double radius) {
        int removed = 0;
        for (Iterator<Map.Entry<UUID, HorizonSedan>> it = cars.entrySet().iterator(); it.hasNext(); ) {
            HorizonSedan car = it.next().getValue();
            if (owner != null && !owner.equals(car.owner)) {
                continue;
            }
            if (origin != null && (!car.anchor.getWorld().equals(origin.getWorld())
                    || car.anchor.getLocation().distanceSquared(origin) > radius * radius)) {
                continue;
            }
            backendFor(car).remove(car);
            it.remove();
            removed++;
        }
        return removed;
    }

    /** The backend that produced this car (a spawn may have fallen back to display). */
    private SedanBackend backendFor(HorizonSedan car) {
        return "display".equals(car.renderer) ? displayBackend : backend;
    }

    public static Location groundLocation(World world, double x, double z, float yaw) {
        int y = world.getHighestBlockYAt((int) Math.floor(x), (int) Math.floor(z));
        return new Location(world, x, y + 0.001D, z, yaw, 0.0F);
    }

    private void tick() {
        for (Iterator<HorizonSedan> it = cars.values().iterator(); it.hasNext(); ) {
            HorizonSedan car = it.next();
            if (car.removed || !car.anchor.isValid()) {
                backendFor(car).remove(car);
                it.remove();
                continue;
            }
            tickCar(car);
        }
    }

    private void tickCar(HorizonSedan car) {
        double maxSpeed = plugin.getConfig().getDouble("vehicle.max-speed", 13.0D);
        double sprintBoost = plugin.getConfig().getDouble("vehicle.sprint-boost", 5.0D);
        double accel = plugin.getConfig().getDouble("vehicle.engine-accel", 9.0D);
        double brake = plugin.getConfig().getDouble("vehicle.brake-decel", 14.0D);
        double turnRate = plugin.getConfig().getDouble("vehicle.turn-rate", 1.75D);

        Player driver = null;
        for (org.bukkit.entity.Entity passenger : car.seat.getPassengers()) {
            if (passenger instanceof Player player) {
                driver = player;
                break;
            }
        }

        Input input = driver != null ? driver.getCurrentInput() : null;
        boolean forward = input != null && input.isForward();
        boolean backward = input != null && input.isBackward();
        boolean left = input != null && input.isLeft();
        boolean right = input != null && input.isRight();
        boolean sprint = input != null && input.isSprint();
        boolean brakeKey = input != null && input.isJump();

        double dt = 1.0D / 20.0D;
        double engine = (sprint ? maxSpeed + sprintBoost : maxSpeed);

        if (forward && !backward) {
            car.speed += accel * dt;
        } else if (backward && !forward) {
            car.speed -= accel * 0.6D * dt;   // weaker reverse gear
        } else {
            // engine braking / rolling resistance
            double drag = 6.0D * dt;
            if (Math.abs(car.speed) <= drag) {
                car.speed = 0.0D;
            } else {
                car.speed -= Math.signum(car.speed) * drag;
            }
        }
        if (brakeKey) {
            double b = brake * dt;
            if (Math.abs(car.speed) <= b) {
                car.speed = 0.0D;
            } else {
                car.speed -= Math.signum(car.speed) * b;
            }
        }
        car.speed = Math.max(-engine * 0.35D, Math.min(engine, car.speed));

        // Steering: yaw increases turning right in vanilla; reverse flips it.
        int steer = (right ? 1 : 0) - (left ? 1 : 0);
        double speedFactor = Math.min(1.0D, Math.abs(car.speed) / 6.0D);
        if (steer != 0 && Math.abs(car.speed) > 0.25D) {
            car.yawDegrees += (float) (steer * turnRate * speedFactor * Math.signum(car.speed) * dt * 57.29577951308232D);
        }

        // Integrate position; snap to the ground each tick.
        Location current = car.anchor.getLocation();
        double yaw = Math.toRadians(car.yawDegrees);
        Vector forwardVec = new Vector(-Math.sin(yaw), 0.0D, Math.cos(yaw));
        double nx = current.getX() + forwardVec.getX() * car.speed * dt;
        double nz = current.getZ() + forwardVec.getZ() * car.speed * dt;
        Location next = groundLocation(current.getWorld(), nx, nz, car.yawDegrees);
        car.anchor.teleport(next);

        // Visuals: spin wheels with distance, steer the front axle.
        car.wheelSpin += (float) (car.speed * dt / SedanRigging.WHEEL_RADIUS);
        backendFor(car).place(car, (float) (steer * 0.42D));
    }
}
