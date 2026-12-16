# Fill Layer Plus

A small Krita plugin that creates a color Fill Layer using the current
foreground color without opening the Fill Layer dialog.

## Installation

1. Download `fill_layer_plus.zip`.
2. In Krita, go to **Tools -> Scripts -> Import Python Plugin from File...**
   and select the zip.
3. Restart Krita.
4. Go to **Settings -> Configure Krita -> Python Plugin Manager**, enable
   **Fill Layer Plus**, and click **OK**.
5. Restart Krita again.

## Usage

Use **Tools -> Scripts -> Fill Layer with Foreground Color**.

The plugin creates a new color Fill Layer with the current foreground color.
The layer is placed above the active layer. If the active layer is an expanded
group, the Fill Layer is placed at the top inside that group. If the group is
collapsed, the Fill Layer is placed above the group, like a normal new layer.
When a selection is active, the Fill Layer uses that selection; otherwise it
fills the whole canvas.

The new layer becomes the active layer. Its name follows Krita's normal
numbering, for example `Fill Layer 1`, `Fill Layer 2`, and so on.

## Keyboard shortcut

After the plugin is enabled and Krita has restarted:

1. Open **Settings -> Configure Krita -> Keyboard Shortcuts**.
2. Search for **Fill Layer with Foreground Color**.
3. Assign a key.

The plugin does not set a default shortcut, so your own shortcut is kept.

## Limits

- The active document must be open and have an active view.
- The plugin creates a color Fill Layer. It does not fill a paint layer with
  pixels.
- The Fill Layer uses the foreground color at the moment the action runs.
- Krita 5 and Krita 6 development builds are supported.
