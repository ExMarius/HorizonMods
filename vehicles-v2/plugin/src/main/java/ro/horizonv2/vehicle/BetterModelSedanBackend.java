package ro.horizonv2.vehicle;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import kr.toxicity.model.api.BetterModel;
import kr.toxicity.model.api.bukkit.platform.BukkitAdapter;
import kr.toxicity.model.api.bone.RenderedBone;
import kr.toxicity.model.api.data.renderer.ModelRenderer;
import kr.toxicity.model.api.tracker.EntityTracker;

import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.plugin.java.JavaPlugin;
import org.joml.Quaternionf;

/**
 * BetterModel backend: renders the sedan through the BetterModel engine from
 * {@code plugins/BetterModel/models/v2_sedan.bbmodel}. The model is attached to
 * the invisible Pig seat and synced by BetterModel, so the body (and its four
 * wheel bones) follow the vehicle automatically. Wheel spin/steering is applied
 * as per-bone rotation modifiers reading this sedan's state.
 *
 * Requires the BetterModel plugin (2.2.x for Paper 1.21.4) and its generated
 * resource pack to be served to clients. Loaded only when BetterModel is enabled.
 */
public final class BetterModelSedanBackend implements SedanBackend {
    private final JavaPlugin plugin;
    private final Map<UUID, EntityTracker> trackers = new HashMap<>();

    public BetterModelSedanBackend(JavaPlugin plugin) {
        this.plugin = plugin;
    }

    @Override
    public String name() {
        return "bettermodel";
    }

    @Override
    public HorizonSedan spawn(World world, Location location, UUID owner) {
        ModelRenderer renderer = BetterModel.model("v2_sedan").orElse(null);
        if (renderer == null) {
            throw new IllegalStateException(
                    "BetterModel is enabled but model 'v2_sedan' is not loaded "
                            + "(expected plugins/BetterModel/models/v2_sedan.bbmodel)");
        }
        HorizonSedan car = SedanRigging.create(world, location, owner);
        car.renderer = name();
        EntityTracker tracker = renderer.create(BukkitAdapter.adapt(car.seat));
        applyWheel(tracker, car, "wheel_fl", true);
        applyWheel(tracker, car, "wheel_fr", true);
        applyWheel(tracker, car, "wheel_rl", false);
        applyWheel(tracker, car, "wheel_rr", false);
        trackers.put(car.id, tracker);
        return car;
    }

    @Override
    public void place(HorizonSedan car, float steerRadians) {
        // The model is synced to the rig by BetterModel itself; we only update state.
        car.steerRadians = steerRadians;
    }

    @Override
    public void remove(HorizonSedan car) {
        car.removed = true;
        EntityTracker tracker = trackers.remove(car.id);
        if (tracker != null) {
            try {
                tracker.close();
            } catch (Throwable t) {
                plugin.getLogger().warning("BetterModel tracker close failed: " + t);
            }
        }
        SedanRigging.removeRig(car);
    }

    private void applyWheel(EntityTracker tracker, HorizonSedan car, String bone, boolean steered) {
        RenderedBone rendered = tracker.bone(b -> b.name().name().equalsIgnoreCase(bone));
        if (rendered == null) {
            plugin.getLogger().warning("BetterModel: bone '" + bone + "' not found in v2_sedan");
            return;
        }
        rendered.addRotationModifier(b -> true,
                q -> new Quaternionf().rotateY(steered ? car.steerRadians : 0.0F).rotateX(car.wheelSpin));
    }
}
