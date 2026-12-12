package ro.horizonv2.vehicle;

import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.UUID;

import net.kyori.adventure.text.Component;
import org.bukkit.configuration.file.FileConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;

/**
 * Sends the configured mandatory resource pack on join. The UUID is the
 * RFC-4122 v5 (SHA-1, URL namespace) of the pack URL, so a plugin-sent pack
 * carries the same identifier as a server.properties-supplied pack and vanilla
 * clients deduplicate instead of reloading twice.
 */
public final class PackSender {
    private static final UUID URL_NAMESPACE = UUID.fromString("6ba7b811-9dad-11d1-80b4-00c04fd430c8");

    private PackSender() {
    }

    public static boolean send(JavaPlugin plugin, Player player) {
        FileConfiguration config = plugin.getConfig();
        String url = config.getString("resource-pack.url", "").trim();
        if (url.isEmpty()) {
            if (player.isOp()) {
                player.sendRichMessage("<yellow>[V2] Configurează resource-pack.url înainte de testare.</yellow>");
            }
            return false;
        }
        String hash = config.getString("resource-pack.sha1", "").trim();
        boolean required = config.getBoolean("resource-pack.required", true);
        String prompt = config.getString("resource-pack.prompt", "Acest resource pack este necesar pentru vehicule.");
        player.setResourcePack(serverPackId(url), url, hash.isEmpty() ? null : hash,
                Component.text(prompt), required);
        return true;
    }

    static UUID serverPackId(String url) {
        ByteBuffer namespace = ByteBuffer.allocate(16);
        namespace.putLong(URL_NAMESPACE.getMostSignificantBits());
        namespace.putLong(URL_NAMESPACE.getLeastSignificantBits());
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-1");
            digest.update(namespace.array());
            byte[] hashed = digest.digest(url.getBytes(StandardCharsets.UTF_8));
            hashed[6] = (byte) ((hashed[6] & 0x0f) | 0x50);
            hashed[8] = (byte) ((hashed[8] & 0x3f) | 0x80);
            ByteBuffer buffer = ByteBuffer.wrap(hashed);
            return new UUID(buffer.getLong(), buffer.getLong());
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-1 is part of every JRE", e);
        }
    }
}
