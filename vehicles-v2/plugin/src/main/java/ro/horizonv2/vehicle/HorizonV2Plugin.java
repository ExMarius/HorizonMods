package ro.horizonv2.vehicle;

import org.bukkit.plugin.java.JavaPlugin;

public final class HorizonV2Plugin extends JavaPlugin {
    private VehicleRegistry registry;

    @Override
    public void onEnable() {
        saveDefaultConfig();
        SedanBackend backend = selectBackend();
        registry = new VehicleRegistry(this, backend);
        registry.start();
        getServer().getPluginManager().registerEvents(new HorizonListener(this, registry), this);
        HorizonCommand command = new HorizonCommand(this, registry);
        if (getCommand("v2") != null) {
            getCommand("v2").setExecutor(command);
            getCommand("v2").setTabCompleter(command);
        }
        getLogger().info("HorizonVehiclesV2 enabled (sedan v0.2). Renderer: " + backend.name());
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

    /**
     * Picks the BetterModel backend when the engine is present, otherwise the
     * built-in display-item renderer. Any failure to load the BetterModel backend
     * degrades gracefully to the display renderer.
     */
    private SedanBackend selectBackend() {
        if (getServer().getPluginManager().getPlugin("BetterModel") != null) {
            try {
                return (SedanBackend) Class.forName("ro.horizonv2.vehicle.BetterModelSedanBackend")
                        .getConstructor(JavaPlugin.class).newInstance(this);
            } catch (Throwable t) {
                getLogger().warning("BetterModel is installed but its backend failed to load: " + t);
            }
        }
        getLogger().info("BetterModel not active; using the display-item renderer.");
        return new DisplaySedanBackend();
    }
}
