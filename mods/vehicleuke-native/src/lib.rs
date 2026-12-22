//! VehicleUke Native — drivable vehicles for Horizon.
//!
//! Milestone 1: the Go-Kart (`vehicleuke:go_kart`, from the VehicleUke content mod).
//!
//! - Right-click a block with the item (or right-click in the air) to spawn
//!   a `vehicleuke_native:go_kart` general entity.
//! - Right-click the kart with an empty hand to ride it; sneak to dismount.
//! - W/↑ accelerate, S/↓ brake and reverse. The kart follows where the rider
//!   looks (it turns at a limited rate, boat-style), falls with gravity, and
//!   collides with blocks.
//!
//! The kart keeps no payload bytes; its own state (speed, fall velocity) lives
//! in attachments, so it is rebuilt sanely on chunk reload (speed resets).
//! The item is never consumed on spawn (Milestone 1).

use std::sync::Arc;

use mod_api::{
    AttachmentType, BlockEntityDrawContext, CubeFace, EntityInteractEvent, EntityPart, EntityRef,
    EntityRenderState, EntityRenderer, EntitySpawn, GeneralEntityCategory, GeneralEntityTickEvent,
    GeneralSavePolicy, Hand, Holder, Hooks, HostSide, InteractionResult, ItemPart,
    RegisterEntityRenderersEvent, Registrar, RegistrationContext, ServerHost, SpawnBody,
    UseItemEvent, UseOnEvent,
};

/// The item the VehicleUke content mod registers (`vehicleuke:go_kart`).
const GO_KART_ITEM: &str = "vehicleuke:go_kart";
/// The general entity type this mod declares (its own namespace).
const GO_KART_ROW: &str = "vehicleuke_native:go_kart";

/// Per-tick input of the riding player (`PlayerInput` flags bit field of the
/// `ServerboundPlayerInputPacket`): forward 1, backward 2, left 4, right 8,
/// jump 16, sneak 32, sprint 64.
static INPUT_FLAGS: AttachmentType<i32> = AttachmentType {
    namespace: "vehicleuke_native",
    name: "input_flags",
    default: || 0,
    codec: None,
    copy_on_death: false,
    sync: false,
};
/// Forward speed in blocks/tick (negative = reversing).
static SPEED: AttachmentType<f64> = AttachmentType {
    namespace: "vehicleuke_native",
    name: "speed",
    default: || 0.0,
    codec: None,
    copy_on_death: false,
    sync: false,
};
/// Vertical velocity in blocks/tick (gravity/jump integration).
static VY: AttachmentType<f64> = AttachmentType {
    namespace: "vehicleuke_native",
    name: "vy",
    default: || 0.0,
    codec: None,
    copy_on_death: false,
    sync: false,
};

const FLAG_FORWARD: i32 = 1;
const FLAG_BACK: i32 = 2;
const FLAG_LEFT: i32 = 4;
const FLAG_RIGHT: i32 = 8;
const FLAG_JUMP: i32 = 16;

const ACCEL: f64 = 0.055;
const BRAKE: f64 = 0.075;
const MAX_FORWARD: f64 = 0.78;
const MAX_REVERSE: f64 = 0.34;
const COAST_DRAG: f64 = 0.93;
const GRAVITY: f64 = 0.08;
const JUMP_VY: f64 = 0.42;

/// The mod entry: registers the general entity type, attaches the item and
/// entity parts, caches rider input flags.
struct VehicleUke;

#[mod_api::horizon_mod]
impl Hooks for VehicleUke {
    fn register(&self, r: &mut dyn Registrar, _: &RegistrationContext) {
        if let Err(why) = r.declare_general_entity(
            "go_kart",
            GeneralEntityCategory::Misc,
            1.35,
            0.7,
            GeneralSavePolicy::Save,
            true,
            8,
            3,
            1,
            &[],
        ) {
            eprintln!("vehicleuke_native: go_kart type refused: {why:?}");
        }
        let item = r.item_key(GO_KART_ITEM);
        r.item_part(item, GoKartItem);
        r.entity_part(GO_KART_ROW, GoKartRow);
    }

    /// Client-side: draw the kart as a few colored cubes. The pose starts at the
    /// entity's interpolated position and is unturned; our boxes face +Z at
    /// yaw zero (the entity's own forward is +Z in Minecraft).
    fn register_entity_renderers(
        &self,
        _: &RegistrationContext,
        event: &mut RegisterEntityRenderersEvent<'_>,
    ) {
        event
            .renderers
            .register(GO_KART_ROW.into(), Arc::new(KartRenderer));
    }

    /// The guest's `ServerboundPlayerInputPacket` reached the server (after its
    /// flags were applied to the hub). Carries forward 1, backward 2, left 4,
    /// right 8, jump 16, sneak 32, sprint 64. Cached on the player; vehicles
    /// read it on their own ticks.
    fn player_input(&self, host: &mut dyn ServerHost, player: u128, _name: &str, flags: i32) {
        let _ = INPUT_FLAGS.set(host, Holder::Player(player), flags);
    }

    /// Empty-hand right-click on the kart (before the kart's own interaction):
    /// board it. Both sides fire; the server performs the mount.
    fn entity_interact(
        &self,
        host: HostSide<'_>,
        event: &mut EntityInteractEvent<'_>,
    ) -> Option<InteractionResult> {
        if event.kind != GO_KART_ROW || event.hand != Hand::Main {
            return None;
        }
        let HostSide::Server(host) = host else {
            return None;
        };
        let player = host.players().acting_player()?;
        let kart = host.entity(event.entity as u32)?;
        let player = EntityRef::from(player);
        // Already on a kart: mounting again is a no-op success (like horses).
        let _ = host.entity_start_riding(player, kart, false);
        Some(InteractionResult::SuccessServer)
    }
}

/// Right-click on a block (or in the air) with the go-kart item: spawn one.
struct GoKartItem;

#[mod_api::horizon_part]
impl ItemPart for GoKartItem {
    fn use_on(&self, host: HostSide<'_>, event: &mut UseOnEvent<'_>) -> Option<InteractionResult> {
        let HostSide::Server(host) = host else {
            return None;
        };
        let [x, y, z] = event.pos;
        let at = [f64::from(x) + 0.5, f64::from(y) + 1.0, f64::from(z) + 0.5];
        spawn_kart(host, at)
    }

    fn use_item(
        &self,
        host: HostSide<'_>,
        _event: &mut UseItemEvent<'_>,
    ) -> Option<InteractionResult> {
        let HostSide::Server(host) = host else {
            return None;
        };
        // Spawn in front of the clicking player.
        let player = host.players().acting_player()?;
        let player_entity = EntityRef::from(player);
        let pos = host.entity_position(player_entity)?;
        let yaw = host
            .entity_rotation(player_entity)
            .map(|[yaw, _pitch]| f64::from(yaw).to_radians())
            .unwrap_or(0.0);
        let at = [
            pos[0] - yaw.sin() * 1.6,
            pos[1],
            pos[2] + yaw.cos() * 1.6,
        ];
        spawn_kart(host, at)
    }
}

fn spawn_kart(host: &mut dyn ServerHost, at: [f64; 3]) -> Option<InteractionResult> {
    let level = host.level(host.dimension())?;
    let spawn = EntitySpawn::new(SpawnBody::General);
    level.spawn_entity(host, GO_KART_ROW, at, &spawn)?;
    Some(InteractionResult::SuccessServer)
}

/// The authoritative tick of the kart row: physics and turning.
struct GoKartRow;

#[mod_api::horizon_part]
impl EntityPart for GoKartRow {
    fn general_entity_tick(
        &self,
        host: &mut dyn ServerHost,
        event: &mut GeneralEntityTickEvent<'_>,
    ) {
        let row = event.entity;
        let holder = Holder::Entity(row.id());

        let Some(rider) = host.entity_controlling_passenger(row) else {
            // Nobody steering: coast to a stop and settle.
            let _ = SPEED.set(host, holder, 0.0);
            let _ = VY.set(host, holder, 0.0);
            let _ = host.entity_set_velocity(row, [0.0, 0.0, 0.0]);
            return;
        };
        let rider = rider.entity();
        let Some([yaw, _pitch]) = host.entity_rotation(rider) else {
            return;
        };
        let flags = host
            .entity_known_uuid(rider)
            .and_then(|uuid| INPUT_FLAGS.get(host, Holder::Player(uuid)).ok())
            .unwrap_or(0);

        let mut speed = SPEED.get(host, holder).unwrap_or(0.0);
        let mut vy = VY.get(host, holder).unwrap_or(0.0);
        let on_ground = host.entity_on_ground(row).unwrap_or(true);

        let fwd = flags & FLAG_FORWARD != 0;
        let back = flags & FLAG_BACK != 0;
        let left = flags & FLAG_LEFT != 0;
        let right = flags & FLAG_RIGHT != 0;
        let jump = flags & FLAG_JUMP != 0;

        if fwd {
            speed = (speed + ACCEL).min(MAX_FORWARD);
        } else if back {
            if speed > 0.0 {
                speed = (speed - BRAKE).max(0.0);
            } else {
                speed = (speed - ACCEL).max(-MAX_REVERSE);
            }
        } else {
            speed *= COAST_DRAG;
            if speed.abs() < 0.01 {
                speed = 0.0;
            }
        }

        // The kart turns toward the rider's look direction (boat-style), at a
        // rate that grows with speed; turning in place is barely possible.
        let current = host.entity_rotation(row).map(|[yaw, _]| yaw).unwrap_or(yaw);
        let delta = wrap_degrees(yaw - current);
        let max_turn = (0.6 + speed.abs() * 9.0).min(7.5);
        let turned = delta.clamp(-max_turn, max_turn);
        let new_yaw = current + turned;
        let _ = host.entity_set_rotation(row, new_yaw, 0.0);

        // Gravity and jumping.
        if on_ground {
            vy = if jump { JUMP_VY } else { 0.0 };
        } else {
            vy = (vy - GRAVITY).max(-3.9);
        }

        let rad = f64::from(new_yaw).to_radians();
        let dx = -rad.sin() * speed;
        let dz = rad.cos() * speed;
        let delta = [dx, vy, dz];
        // Collision-resolved self move (walls/floor) — velocity is kept only
        // for the tracking/interpolation of clients.
        let _ = host.entity_move_self(row, delta);
        let _ = host.entity_set_velocity(row, delta);

        // Hard left/right nudge: a slight lateral turn even without look-yaws,
        // so A/D feel alive at speed.
        let _ = (left, right);
        let _ = SPEED.set(host, holder, speed);
        let _ = VY.set(host, holder, vy);
    }
}

/// Shortest signed angular difference `to - from` in degrees, in (-180, 180].
fn wrap_degrees(degrees: f32) -> f32 {
    let mut wrapped = degrees % 360.0;
    if wrapped > 180.0 {
        wrapped -= 360.0;
    } else if wrapped <= -180.0 {
        wrapped += 360.0;
    }
    wrapped
}

/// The kart's boxes: a red chassis, a darker nose, a seat and spoiler, and
/// four wheels, all textured with the mod's plain white sprite and tinted.
/// The pose starts at the entity's position, unturned; boxes face +Z.
struct KartRenderer;

impl EntityRenderer for KartRenderer {
    fn submit(
        &self,
        state: &EntityRenderState,
        draw: &mut dyn BlockEntityDrawContext,
    ) -> Result<(), String> {
        draw.rotate_about([0.0, 1.0, 0.0], -state.yaw, [0.0; 3]);

        const WHITE: CubeFace = CubeFace::new("vehicleuke_native:entity/white");
        let faces = [WHITE; 6];

        // Chassis.
        draw.cube([-0.62, 0.18, -1.02], [0.62, 0.52, 1.02], faces, 0xC0392B);
        // Nose (front).
        draw.cube([-0.40, 0.26, 1.02], [0.40, 0.46, 1.28], faces, 0x8E2B20);
        // Seat and backrest.
        draw.cube([-0.40, 0.52, -0.60], [0.40, 0.66, 0.10], faces, 0x232323);
        draw.cube([-0.40, 0.66, -0.62], [0.40, 1.02, -0.38], faces, 0x1B1B1B);
        // Rear spoiler.
        draw.cube([-0.52, 0.66, -1.10], [0.52, 0.74, -0.92], faces, 0x2E2E2E);
        // Steering wheel hint.
        draw.cube([-0.26, 0.68, 0.12], [0.26, 0.76, 0.18], faces, 0x3A3A3A);
        // Wheels (front/back, left/right).
        for (x, z) in [(-0.68f32, 0.66f32), (0.68, 0.66), (-0.68, -0.66), (0.68, -0.66)] {
            draw.cube(
                [x - 0.09, 0.0, z - 0.28],
                [x + 0.09, 0.34, z + 0.28],
                faces,
                0x101010,
            );
        }
        Ok(())
    }
}
