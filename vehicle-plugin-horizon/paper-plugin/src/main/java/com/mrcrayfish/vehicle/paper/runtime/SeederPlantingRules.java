package com.mrcrayfish.vehicle.paper.runtime;

import org.bukkit.Material;

/** Vanilla crops whose planting behavior fits one farmland cell. Does not
 * access a world, consume items or authorize block changes. Melon/pumpkin
 * stems are deliberately excluded until fruit spacing is designed. */
final class SeederPlantingRules {
    private SeederPlantingRules() {}
    static Material cropFor(Material supply) {
        if (supply == null) return null;
        return switch (supply) {
            case WHEAT_SEEDS -> Material.WHEAT;
            case BEETROOT_SEEDS -> Material.BEETROOTS;
            case CARROT -> Material.CARROTS;
            case POTATO -> Material.POTATOES;
            default -> null;
        };
    }
    static boolean canPlant(Material soil, Material target, Material supply) {
        return soil == Material.FARMLAND && target == Material.AIR && cropFor(supply) != null;
    }
}
