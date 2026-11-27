## 4.1 — Dashboard labels

- Bilingual descriptive labels and raw-value notes for BAT, SS and VOC.
- No changes to storage, API or integration identifiers.

# 4.0 release candidate
- MIT license for project source, excluding vendor firmware and third-party dependencies.
- Preserve configuration ownership and merge connector settings.
- Automatic rollback on detected upgrade failures.
- Exclude private local files from Docker build context.
- Document supported firmware and outstanding validation.

## Publication preparation
- Preserve the hardware-validated dashboard with SVG icons.
- Skip disabled integration connection tests and show a readable message.
- Add bilingual installation, protocol, hardware and reverse-engineering notes.

## 4.2
- Decode battery percentage and external power; preserve raw samples.
- Decode six sensor states using Android BLE mapping (HTTPS mapping inferred).
- Show last live button press and publish its timestamp to OpenHAB.
- Color IAQ, CO2 and particulate readings using Acer Android thresholds.
- VOC remains raw: cloud conversion is not established.
