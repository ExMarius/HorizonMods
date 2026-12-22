//! The Horizon Vehicles native mod for Horizon 26.3: Go-Kart, Quad Bike ATV,
//! 4x4 Off-Roader and the Romanian police fleet, ported from the legacy
//! `.hnmod` mixin bundle to the flat `.hmod` package (SDK hooks and parts).
//!
//! This is a staged port. The pure-Rust rules live in `runtime` (physics,
//! tuning, fuel, persistence, network codecs, unit tested); the hooks map to
//! the legacy `native_*` calls one area at a time.
mod runtime;

use std::collections::HashMap;
use std::sync::{Arc, Mutex, OnceLock};

use mod_api::{
    ComponentTypesEvent, Hooks, IPayloadContext, IPayloadHandler, Item, ItemsEvent,
    KeyMappingsRegistrar, KeyRegistration, PayloadBytes, PayloadHandleError, PayloadId, Rarity,
    Registrar, RegistrationContext, StandaloneModelsEvent,
};

#[derive(Default)]
struct Mod;

// ---------------------------------------------------------------------------
// Client -> Server channels: driving input and vehicle actions.
// ---------------------------------------------------------------------------

fn server_inputs() -> &'static Mutex<HashMap<u128, runtime::DriveInput>> {
    static INPUTS: OnceLock<Mutex<HashMap<u128, runtime::DriveInput>>> = OnceLock::new();
    INPUTS.get_or_init(|| Mutex::new(HashMap::new()))
}

fn server_actions() -> &'static Mutex<Vec<(u128, Vec<u8>)>> {
    static ACTIONS: OnceLock<Mutex<Vec<(u128, Vec<u8>)>>> = OnceLock::new();
    ACTIONS.get_or_init(|| Mutex::new(Vec::new()))
}

/// Latest server -> client garage/fuel sync, decoded from the `gokart:sync` channel.
fn client_sync() -> &'static Mutex<Option<(bool, Vec<runtime::ClientKartView>)>> {
    static SYNC: OnceLock<Mutex<Option<(bool, Vec<runtime::ClientKartView>)>>> = OnceLock::new();
    SYNC.get_or_init(|| Mutex::new(None))
}

fn player_uuid(context: &mut dyn IPayloadContext) -> Result<u128, PayloadHandleError> {
    context
        .player()
        .map(|player| player.uuid())
        .map_err(|_| PayloadHandleError::Failed("gokart: payload without a player".to_string()))
}

struct InputPayload;

impl IPayloadHandler for InputPayload {
    fn handle(
        &self,
        payload: PayloadBytes,
        context: &mut dyn IPayloadContext,
    ) -> Result<(), PayloadHandleError> {
        let Some(input) = runtime::DriveInput::decode_packet(&payload.0) else {
            return Err(PayloadHandleError::Failed(
                "gokart:input: malformed drive input".to_string(),
            ));
        };
        let player = player_uuid(context)?;
        server_inputs().lock().expect("gokart inputs").insert(player, input);
        Ok(())
    }
}

struct ActionPayload;

impl IPayloadHandler for ActionPayload {
    fn handle(
        &self,
        payload: PayloadBytes,
        context: &mut dyn IPayloadContext,
    ) -> Result<(), PayloadHandleError> {
        if payload.0.is_empty() {
            return Err(PayloadHandleError::Failed(
                "gokart:action: empty action".to_string(),
            ));
        }
        let player = player_uuid(context)?;
        server_actions().lock().expect("gokart actions").push((player, payload.0));
        Ok(())
    }
}

struct SyncPayload;

impl IPayloadHandler for SyncPayload {
    fn handle(
        &self,
        payload: PayloadBytes,
        _context: &mut dyn IPayloadContext,
    ) -> Result<(), PayloadHandleError> {
        // A 5-byte `[255, id0..id3]` message opens the garage on that entity.
        if payload.0.len() == 5 && payload.0[0] == 255 {
            // TODO(stage: client): surface "open garage for entity" to the client state.
            return Ok(());
        }
        let Some((require_fuel, views)) = runtime::decode_sync_packet(&payload.0) else {
            return Err(PayloadHandleError::Failed(
                "gokart:sync: malformed sync packet".to_string(),
            ));
        };
        *client_sync().lock().expect("gokart sync") = Some((require_fuel, views));
        Ok(())
    }
}

#[mod_api::horizon_mod]
impl Hooks for Mod {
    /// Startup registrations: Controls key bindings and the network channels.
    fn register(&self, registrar: &mut dyn Registrar, _context: &RegistrationContext) {
        registrar.register_key_mapping(
            KeyRegistration::new("horn", "key.keyboard.h").label("Vehicle Horn / Claxon"),
        );
        registrar.register_key_mapping(
            KeyRegistration::new("garage", "key.keyboard.k").label("Vehicle Garage & Paint Shop / Garaj"),
        );

        let mut payloads = registrar.payload_handlers();
        {
            let mut server = payloads.registrar("1");
            server.play_to_server(PayloadId(runtime::CHAN_INPUT.into()), Arc::new(InputPayload));
            server.play_to_server(PayloadId(runtime::CHAN_ACTION.into()), Arc::new(ActionPayload));
        }
        {
            let mut client = payloads.registrar("1");
            client.play_to_client(PayloadId(runtime::CHAN_SYNC.into()), Some(Arc::new(SyncPayload)));
        }
    }

    /// Register the kart's NBT data components before content loads.
    fn component_types(&self, _context: &RegistrationContext, event: &mut ComponentTypesEvent<'_>) {
        event.types.push(runtime::COMP_KART_DATA.into());
        event.types.push(runtime::COMP_JERRY_FUEL.into());
    }

    /// Declare the items the mod adds (legacy `items()`).
    fn items(&self, _context: &RegistrationContext, event: &mut ItemsEvent<'_>) {
        let mut push_item = |id: &str, max_stack: u8, rarity: Rarity| {
            let mut item = Item::new(id, "minecraft:iron_ingot");
            item.max_stack_size = Some(max_stack);
            item.rarity = Some(rarity);
            event.items.push(item);
        };
        push_item(runtime::ITEM_GO_KART, 1, Rarity::Uncommon);
        push_item(runtime::ITEM_OFF_ROADER, 1, Rarity::Rare);
        push_item(runtime::ITEM_QUAD_BIKE, 1, Rarity::Uncommon);
        push_item(runtime::ITEM_ATV, 1, Rarity::Uncommon);
        push_item(runtime::ITEM_AMBULANCE, 1, Rarity::Rare);
        push_item(runtime::ITEM_SMURD, 1, Rarity::Rare);
        push_item(runtime::ITEM_FIRE_TRUCK, 1, Rarity::Rare);
        push_item("gokart:street_coupe", 1, Rarity::Rare);
        push_item("gokart:muscle_car", 1, Rarity::Rare);
        push_item("gokart:supercar", 1, Rarity::Rare);
        push_item("gokart:city_suv", 1, Rarity::Rare);
        push_item("gokart:taxi", 1, Rarity::Rare);
        push_item("gokart:brigadeiro", 1, Rarity::Rare);
        push_item(runtime::ITEM_POLICE_CAR, 1, Rarity::Epic);
        push_item(runtime::ITEM_ENGINE_IRON, 1, Rarity::Common);
        push_item(runtime::ITEM_ENGINE_GOLD, 1, Rarity::Uncommon);
        push_item(runtime::ITEM_ENGINE_DIAMOND, 1, Rarity::Rare);
        push_item(runtime::ITEM_WHEEL_STANDARD, 16, Rarity::Common);
        push_item(runtime::ITEM_WHEEL_SPORTS, 16, Rarity::Common);
        push_item(runtime::ITEM_WHEEL_RACING, 16, Rarity::Uncommon);
        push_item(runtime::ITEM_WRENCH, 1, Rarity::Common);
        push_item(runtime::ITEM_JERRY_CAN, 1, Rarity::Common);
    }

    /// Declare the standalone 3D vehicle models the client bakes once per load.
    fn standalone_models(&self, _context: &RegistrationContext, event: &mut StandaloneModelsEvent<'_>) {
        for model in runtime::STANDALONE_MODELS
            .into_iter()
            .chain(runtime::SUPERCAR_PAINT_MODELS)
            .chain(runtime::BRIGADEIRO_PAINT_MODELS)
        {
            event.models.push(model.into());
        }
    }
}
