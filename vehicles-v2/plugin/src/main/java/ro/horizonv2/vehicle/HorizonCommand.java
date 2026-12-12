package ro.horizonv2.vehicle;

import java.util.List;
import java.util.Locale;

import org.bukkit.command.Command;
import org.bukkit.command.CommandExecutor;
import org.bukkit.command.CommandSender;
import org.bukkit.command.TabCompleter;
import org.bukkit.entity.Player;

public final class HorizonCommand implements CommandExecutor, TabCompleter {
    private static final List<String> SUBCOMMANDS = List.of("give", "spawn", "despawn", "pack", "list", "info");

    private final HorizonV2Plugin plugin;
    private final VehicleRegistry registry;

    public HorizonCommand(HorizonV2Plugin plugin, VehicleRegistry registry) {
        this.plugin = plugin;
        this.registry = registry;
    }

    @Override
    public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
        if (args.length == 0) {
            sender.sendMessage("/v2 give | spawn | despawn | pack | list | info");
            return true;
        }
        String sub = args[0].toLowerCase(Locale.ROOT);
        switch (sub) {
            case "give" -> {
                if (!sender.hasPermission("horizonv2.admin")) {
                    sender.sendRichMessage("<red>Nu ai permisiunea pentru /v2 give.</red>");
                    return true;
                }
                if (!(sender instanceof Player player)) {
                    sender.sendMessage("Doar jucătorii primesc itemul.");
                    return true;
                }
                player.getInventory().addItem(SpawnItem.sedan());
                player.sendRichMessage("<green>Ai primit Horizon Sedan.</green>");
            }
            case "spawn" -> {
                if (!(sender instanceof Player player)) {
                    sender.sendMessage("Doar jucătorii pot spawna.");
                    return true;
                }
                HorizonSedan car = registry.spawn(player.getWorld(), player.getLocation(), player.getUniqueId());
                car.seat.addPassenger(player);
                player.sendRichMessage("<green>Sedan spawnat.</green>");
            }
            case "despawn" -> {
                if (!(sender instanceof Player player)) {
                    sender.sendMessage("Doar jucătorii pot folosi /v2 despawn.");
                    return true;
                }
                int removed = registry.despawnOwned(player.getUniqueId(), player.getLocation(), 128.0D);
                player.sendRichMessage("<green>" + removed + " vehicul(e) șterse.</green>");
            }
            case "pack" -> {
                if (!(sender instanceof Player player)) {
                    sender.sendMessage("Doar jucătorii pot primi pack-ul.");
                    return true;
                }
                boolean sent = PackSender.send(plugin, player);
                player.sendRichMessage(sent
                        ? "<green>Pack trimis.</green>"
                        : "<yellow>Pack neconfigurat (resource-pack.url lipsește).</yellow>");
            }
            case "list" -> sender.sendRichMessage("<gray>Vehicule v2 active: " + registry.all().size() + "</gray>");
            case "info" -> sender.sendRichMessage("<gray>Renderer: " + registry.backendName() + " | Vehicule: " + registry.all().size() + "</gray>");
            default -> sender.sendMessage("/v2 give | spawn | despawn | pack | list | info");
        }
        return true;
    }

    @Override
    public List<String> onTabComplete(CommandSender sender, Command command, String alias, String[] args) {
        if (args.length == 1) {
            String prefix = args[0].toLowerCase(Locale.ROOT);
            return SUBCOMMANDS.stream().filter(s -> s.startsWith(prefix)).toList();
        }
        return List.of();
    }
}
