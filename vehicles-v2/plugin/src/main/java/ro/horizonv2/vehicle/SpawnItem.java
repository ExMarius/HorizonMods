package ro.horizonv2.vehicle;

import java.util.List;

import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;

/** The spawn item: vanilla paper re-skinned via the pack's item definition. */
public final class SpawnItem {
    public static final NamespacedKey BODY_MODEL = new NamespacedKey("horizonv2", "v2_sedan_body");
    public static final NamespacedKey WHEEL_MODEL = new NamespacedKey("horizonv2", "v2_sedan_wheel");

    private SpawnItem() {
    }

    public static ItemStack sedan() {
        ItemStack stack = new ItemStack(Material.PAPER);
        ItemMeta meta = stack.getItemMeta();
        meta.displayName(Component.text("Horizon Sedan", NamedTextColor.RED)
                .decoration(net.kyori.adventure.text.format.TextDecoration.ITALIC, false));
        meta.lore(List.of(
                Component.text("Click dreapta pentru a spawna.", NamedTextColor.GRAY)
                        .decoration(net.kyori.adventure.text.format.TextDecoration.ITALIC, false)));
        meta.setItemModel(BODY_MODEL);
        stack.setItemMeta(meta);
        return stack;
    }

    public static boolean isSedanSpawn(ItemStack stack) {
        if (stack == null || stack.getType() != Material.PAPER || !stack.hasItemMeta()) {
            return false;
        }
        ItemMeta meta = stack.getItemMeta();
        return BODY_MODEL.equals(meta.getItemModel());
    }
}
