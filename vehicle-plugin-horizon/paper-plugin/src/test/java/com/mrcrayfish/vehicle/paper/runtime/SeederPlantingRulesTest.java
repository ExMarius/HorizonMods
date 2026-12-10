package com.mrcrayfish.vehicle.paper.runtime;

import org.bukkit.Material;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class SeederPlantingRulesTest {
    @Test void mapsOnlyFourSupportedCrops() {
        assertEquals(Material.WHEAT,SeederPlantingRules.cropFor(Material.WHEAT_SEEDS));
        assertEquals(Material.BEETROOTS,SeederPlantingRules.cropFor(Material.BEETROOT_SEEDS));
        assertEquals(Material.CARROTS,SeederPlantingRules.cropFor(Material.CARROT));
        assertEquals(Material.POTATOES,SeederPlantingRules.cropFor(Material.POTATO));
        assertNull(SeederPlantingRules.cropFor(Material.MELON_SEEDS));
        assertNull(SeederPlantingRules.cropFor(Material.PUMPKIN_SEEDS));
        assertNull(SeederPlantingRules.cropFor(null));
    }
    @Test void onlyEmptyFarmlandWithUsableSupplyQualifies() {
        assertTrue(SeederPlantingRules.canPlant(Material.FARMLAND,Material.AIR,Material.CARROT));
        assertFalse(SeederPlantingRules.canPlant(Material.DIRT,Material.AIR,Material.CARROT));
        assertFalse(SeederPlantingRules.canPlant(Material.FARMLAND,Material.WHEAT,Material.CARROT));
        assertFalse(SeederPlantingRules.canPlant(Material.FARMLAND,Material.AIR,Material.DIAMOND));
    }
}
