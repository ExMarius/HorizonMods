package ro.horizonv2.vehicle;

import java.util.List;
import java.util.UUID;

import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.World;
import org.bukkit.entity.ItemDisplay;

/**
 * Fallback renderer: one ItemDisplay for the body and four ItemDisplays for
 * the wheels, teleported manually every tick. Works without any external
 * plugin; needs the horizon-v2 resource pack (item models v2_sedan_body / v2_sedan_wheel).
 */
public final class DisplaySedanBackend implements SedanBackend {

    @Override
    public String name() {
        return "display";
    }

    @Override
    public HorizonSedan spawn(World world, Location location, UUID owner) {
        HorizonSedan car = SedanRigging.create(world, location, owner);
        car.renderer = name();

        car.body = display(world, location, SpawnItem.BODY_MODEL, car);
        car.wheelFrontLeft = display(world, location, SpawnItem.WHEEL_MODEL, car);
        car.wheelFrontRight = display(world, location, SpawnItem.WHEEL_MODEL, car);
        car.wheelRearLeft = display(world, location, SpawnItem.WHEEL_MODEL, car);
        car.wheelRearRight = display(world, location, SpawnItem.WHEEL_MODEL, car);

        SedanGeometry.placeAll(car);
        return car;
    }

    @Override
    public void remove(HorizonSedan car) {
        car.removed = true;
        List.of(car.body, car.wheelFrontLeft, car.wheelFrontRight,
                car.wheelRearLeft, car.wheelRearRight, car.seat, car.anchor)
                .stream()
                .filter(java.util.Objects::nonNull)
                .forEach(org.bukkit.entity.Entity::remove);
    }

    @Override
    public void place(HorizonSedan car, float steerRadians) {
        car.steerRadians = steerRadians;
        SedanGeometry.placeAll(car, steerRadians);
    }

    private static ItemDisplay display(World world, Location location, NamespacedKey model, HorizonSedan car) {
        String tag = "hzn2_" + car.id.toString().replace('-', '_');
        org.bukkit.inventory.ItemStack stack = new org.bukkit.inventory.ItemStack(Material.PAPER);
        var meta = stack.getItemMeta();
        meta.setItemModel(model);
        stack.setItemMeta(meta);
        return world.spawn(location, ItemDisplay.class, disp -> {
            disp.setItemStack(stack);
            disp.setItemDisplayTransform(ItemDisplay.ItemDisplayTransform.NONE);
            disp.setInterpolationDelay(0);
            disp.setInterpolationDuration(1);
            disp.setTeleportDuration(1);
            disp.setInvulnerable(true);
            disp.setPersistent(false);
            disp.setShadowRadius(0.0F);
            disp.setShadowStrength(0.0F);
            SedanRigging.tag(disp, tag, car.id, car.owner);
        });
    }
}
