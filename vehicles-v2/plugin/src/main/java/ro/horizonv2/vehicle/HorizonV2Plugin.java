package ro.horizonv2.vehicle;

import org.bukkit.plugin.java.JavaPlugin;

public final class HorizonV2Plugin extends JavaPlugin {
    private VehicleRegistry registry;

    @Override
    public void onEnable() {
        saveDefaultConfig();
        registry = new VehicleRegistry(this);
        registry.start();
        getServer().getPluginManager().registerEvents(new HorizonListener(this, registry), this);
        HorizonCommand command = new HorizonCommand(this, registry);
        if (getCommand("v2") != null) {
            getCommand("v2").setExecutor(command);
            getCommand("v2").setTabCompleter(command);
        }
        getLogger().info("HorizonVehiclesV2 enabled (sedan v0.1).");
    }

    @Override
    public void onDisable() {
        if (registry != null) {
            registry.stop();
        }
    }

    public VehicleRegistry registry() {
        return registry;
    }
}
