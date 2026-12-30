# [CDA] 🔘 Detached Switch → Light (multi-press)

Control a **connected light** (bulb or light group) from a wall switch wired to
a relay module in **detach-relay** mode (for example a Sonoff MINI-ZB2GS-L on
ZHA). The relay stays powered, and each flip or press only emits an event.

| Presses | Result |
| --- | --- |
| 1 | `light.toggle` on the selected light(s) |
| 2, 3, 4 | Your own actions (empty by default) |
| 5 or more | Nothing |

## Prerequisites

- Home Assistant **2025.5.3** or later.
- A relay module in detach-relay mode that produces **one event per press or
  flip**.
- A connected light or light group.

Set the switch type (**edge** for a rocker, **pulse** for a push button) on the
**module itself**, through its integration or device settings. The blueprint
cannot set it.

## Installation

[Import this blueprint](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fchatondearu%2Fmirabelle-ha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomations%2Fdetached-switch-light.yaml)

Or import manually with this URL:

```
https://github.com/chatondearu/mirabelle-ha-blueprints/blob/main/blueprints/automations/detached-switch-light.yaml
```

## Parameters

| Parameter | Description | Default |
| --- | --- | --- |
| Press triggers | Trigger(s) fired once per press or flip | required |
| Light(s) | Light target toggled by a single press | required |
| 2 presses | Actions for two presses | empty |
| 3 presses | Actions for three presses | empty |
| 4 presses | Actions for four presses | empty |
| Delay between presses | Maximum pause inside one sequence (ms) | `600` |

If the 2, 3 and 4 presses actions are all empty, the light toggles immediately.
Otherwise a single press toggles after the delay has elapsed.

## Picking a ZHA trigger

In the **Press triggers** field, add a trigger in the trigger editor: either a
**Device** trigger of the module, or an **Event** trigger on `zha_event`
filtered with the event data of your module. To find that data, listen to
`zha_event` in **Developer tools → Events** and operate the switch.

For a **two-way** pair, add one trigger per switch: presses from both are counted
together.

If you use a state trigger, set `to` or `from`, otherwise attribute changes are
counted as presses.

> **Not verified on hardware:** which events a given module sends for a press or
> flip (including the MINI-ZB2GS-L) has not been tested. Check with the event
> listener before relying on multi-press.

## Behaviour and limits

- The automation runs in `single` mode: one run counts the whole sequence.
- Presses made **while an action is still running** are ignored. Keep actions
  short; for long sequences, call `script.turn_on`, which does not wait.
- There is no long press.
- Action templates are also evaluated when a run starts. A template reading a
  variable created inside the action (such as a `response_variable`) can fail;
  move that logic into a script.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Nothing happens | Listen to the event and confirm the trigger matches it. |
| One press counts as two | The module or trigger emits two events per press; narrow the trigger. |
| Two presses toggle twice | Increase the delay between presses, or fill the 2 presses action. |

## Changelog

- Initial version.
