package org.bukkit.plugin;public class PluginManager {public java.util.function.Consumer<Object> hook=e->{};public void callEvent(Object e){hook.accept(e);}}
