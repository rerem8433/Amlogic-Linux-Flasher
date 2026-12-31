# Amlogic Linux Flasher

*ParadoxXx Squad* — [Français](#français) · [English](#english)

---

<p align="center">
  <img src="v9.0.png" alt="Amlogic Linux Flasher GUI" width="900"><br>
</p>

## Français

Flash USB des box Android TV Amlogic depuis Linux (Mint, Ubuntu…), avec une interface calquée sur **Amlogic USB Burning Tool**. Plus besoin de redémarrer sous Windows.

L'interface est disponible en **français** et en **anglais** (menu *Langue*). Au premier lancement, la langue du système est choisie automatiquement.

### Éditions

Trois paquets indépendants, installables ensemble :

| Édition | Puces | Mode USB de la box | Outil Amlogic |
|---|---|---|---|
| **v9** | S905, S905X/X2/X3, S905W/D/Y2, S912, S922X, A113, T962 | WorldCup `1b8e:c003` | `update` |
| **v11** | S905X4, S905Y4, S905W2 | ADNL `1b8e:c004` | `adnl_burn_pkg` |
| **v14** | S905X5, S905X5M | ADNL `1b8e:c004` | `adnl_burn_pkg` |

Chaque édition reconnaît une image ou une box de la mauvaise génération et indique laquelle utiliser.

### Installation

```bash
sudo apt install ./amlogic-linux-flasher-v9_9.1_amd64.deb
```

Le paquet installe la règle udev (accès à la box sans `sudo`), `adb` et `fastboot`. Si la box était branchée pendant l'installation, débranche-la et rebranche-la.

### Onglet Flash USB

1. **Paramètres > Importer une image** (ou glisser-déposer un `.img`).
2. Cliquer **Démarrer**.
3. Brancher la box en mode USB burn (bouton reset enfoncé + câble USB). Le flash démarre tout seul.

Tant que **Démarrer** est actif, chaque nouvelle box branchée est flashée à la suite (une box à la fois). Une box qui vient d'être flashée et qui redémarre sur le même port n'est pas reflashée. Une box débranchée disparaît toute seule de la liste (après 20 s si elle vient d'être flashée, le temps d'un éventuel redémarrage).

En v9, la box est identifiée dès le branchement et le SoC est réglé automatiquement :
- **box en mode U-Boot** (elle a encore un firmware) : lecture de son device tree sur l'eMMC, qui donne le nom de la carte (`model`, ex. « X96 Mini » si le fabricant l'a renseigné) ou à défaut la carte de référence Amlogic (ex. `gxl_p281`) ;
- **box en mode ROM** (pas de bootloader valide) : seule la famille de la puce est lisible (ex. « S905X / S905W / S905D / S905L (gxl) »).

La dernière image n'est plus rechargée au démarrage ; pour retrouver ce comportement : **Paramètres > Recharger la dernière image au démarrage**.

| Option | Effet |
|---|---|
| Effacer la flash | *Erase Flash* |
| Réinitialiser après flash | *Reset After Burn* |
| SoC (v9) | `g12a` : S905X2/X3/Y2/D3, S922X — `gxl` : S905/X/W/D, S912 — `axg` : A113 — `txlx` : T962 |
| Vérifier l'image (v11/v14) | Contrôle CRC de l'image avant le flash |
| Fichier mot de passe | Box verrouillées (menu Paramètres) |

Si la box décroche pendant le chargement de DDR / U-Boot (avant toute écriture sur l'eMMC), la v9 recommence automatiquement, jusqu'à 3 fois.

### Onglet ADB / Fastboot

- Redémarrages : fastboot, recovery, **mode USB burn** (`adb reboot update`).
- **Déverrouiller le bootloader** : vérifie que la box est en bootloader (pas en fastbootd), puis `fastboot flashing unlock`.
- **Exécuter un script** : charge le `.cmd` / `.bat` fourni avec le firmware (ex. `Unlock_Bootloader.cmd` de SlimboxTV), en extrait les lignes `adb` / `fastboot` (chemins Windows convertis) et les exécute avec les outils Linux, après aperçu.
- Ligne de commande libre `adb …` / `fastboot …`.

Exemple S905X5 (procédure SlimboxTV) : Recovery > *Reboot to bootloader* → onglet ADB / Fastboot → *Déverrouiller le bootloader* → puis flash dans l'onglet Flash USB.

### Fichiers de l'utilisateur

`apt purge` ne touche pas au dossier personnel. Pour tout remettre à zéro :

| Contenu | Emplacement |
|---|---|
| Réglages | `~/.config/ParadoxXx Squad/amlogic-linux-flasher-vXX.conf` |
| Image décompressée | `~/.cache/amlogic-linux-flasher-vXX/` (menu *Vider le cache de l'image*) |
| Journaux | `~/.local/share/amlogic-linux-flasher-vXX/logs/` |

### Lancer depuis les sources

```bash
sudo apt install python3-pyqt5 libusb-0.1-4 adb fastboot
AMLF_EDITION=9 PYTHONPATH=src python3 -m amlogic_linux_flasher
```

### Construire les .deb

```bash
./packaging/build-deb.sh          # les trois éditions
./packaging/build-deb.sh 14       # une seule
```

---

## English

USB flashing of Amlogic Android TV boxes from Linux (Mint, Ubuntu…), with an interface modelled on **Amlogic USB Burning Tool**. No more rebooting into Windows.

The interface is available in **English** and **French** (*Language* menu). On first launch, the system language is picked automatically.

### Editions

Three independent packages that can be installed side by side:

| Edition | Chips | Box USB mode | Amlogic tool |
|---|---|---|---|
| **v9** | S905, S905X/X2/X3, S905W/D/Y2, S912, S922X, A113, T962 | WorldCup `1b8e:c003` | `update` |
| **v11** | S905X4, S905Y4, S905W2 | ADNL `1b8e:c004` | `adnl_burn_pkg` |
| **v14** | S905X5, S905X5M | ADNL `1b8e:c004` | `adnl_burn_pkg` |

Each edition recognises an image or a box from the wrong generation and tells you which one to use.

### Installation

```bash
sudo apt install ./amlogic-linux-flasher-v9_9.1_amd64.deb
```

The package installs the udev rule (box access without `sudo`), `adb` and `fastboot`. If the box was plugged in during installation, unplug it and plug it back.

### USB Burn tab

1. **Setting > Import image** (or drag and drop an `.img`).
2. Click **Start**.
3. Plug the box in USB burning mode (reset button held + USB cable). Burning starts on its own.

While **Start** is active, every newly plugged box is burned in turn (one box at a time). A box that has just been burned and reboots on the same port is not burned again. An unplugged box disappears from the list on its own (after 20 s if it has just been burned, to allow for a reboot).

In v9, the box is identified as soon as it is plugged and the SoC is selected automatically:
- **box in U-Boot mode** (it still has a firmware): its device tree is read from the eMMC, giving the board name (`model`, e.g. "X96 Mini" if the vendor filled it in) or else the Amlogic reference board (e.g. `gxl_p281`);
- **box in ROM mode** (no valid bootloader): only the chip family can be read (e.g. "S905X / S905W / S905D / S905L (gxl)").

The last image is no longer reloaded at startup; to get that back: **Setting > Reload last image at startup**.

| Option | Effect |
|---|---|
| Erase Flash | *Erase Flash* |
| Reset After Burn | *Reset After Burn* |
| SoC (v9) | `g12a`: S905X2/X3/Y2/D3, S922X — `gxl`: S905/X/W/D, S912 — `axg`: A113 — `txlx`: T962 |
| Check image (v11/v14) | CRC check of the image before burning |
| Password file | Locked boxes (Setting menu) |

If the box drops off USB while DDR / U-Boot is being loaded (before anything is written to the eMMC), v9 retries automatically, up to 3 times.

### ADB / Fastboot tab

- Reboots: fastboot, recovery, **USB burning mode** (`adb reboot update`).
- **Unlock bootloader**: checks the box is in bootloader mode (not fastbootd), then `fastboot flashing unlock`.
- **Run a script**: loads the `.cmd` / `.bat` shipped with the firmware (e.g. SlimboxTV's `Unlock_Bootloader.cmd`), extracts the `adb` / `fastboot` lines (Windows paths converted) and runs them with the Linux tools, after a preview.
- Free command line `adb …` / `fastboot …`.

S905X5 example (SlimboxTV procedure): Recovery > *Reboot to bootloader* → ADB / Fastboot tab → *Unlock bootloader* → then burn in the USB Burn tab.

### User files

`apt purge` does not touch the home folder. To reset everything:

| Content | Location |
|---|---|
| Settings | `~/.config/ParadoxXx Squad/amlogic-linux-flasher-vXX.conf` |
| Unpacked image | `~/.cache/amlogic-linux-flasher-vXX/` (*Clear image cache* menu) |
| Logs | `~/.local/share/amlogic-linux-flasher-vXX/logs/` |

### Run from source

```bash
sudo apt install python3-pyqt5 libusb-0.1-4 adb fastboot
AMLF_EDITION=9 PYTHONPATH=src python3 -m amlogic_linux_flasher
```

### Build the .deb packages

```bash
./packaging/build-deb.sh          # all three editions
./packaging/build-deb.sh 14       # a single one
```

---

## Historique / Changelog

**9.1 / 11.1 / 14.1**
- FR : la dernière image n'est plus rechargée au démarrage (option dans *Paramètres*) · une box débranchée disparaît seule de la liste · v9 : identification du modèle via le device tree (mode U-Boot) et réglage auto du SoC · v9 : délais dépassés et erreurs USB détectés, arrêt immédiat avec consigne si la box reste bloquée après un échec
- EN: the last image is no longer reloaded at startup (option in *Setting*) · an unplugged box disappears from the list on its own · v9: model identification from the device tree (U-Boot mode) and automatic SoC selection · v9: USB timeouts and errors detected, immediate stop with instructions if the box stays stuck after a failure

**9.0 / 11.0 / 14.0** — première version publique / first public release

---

## Crédits / Credits

- `update`, `aml_image_v2_packer` and `adnl_burn_pkg`: Amlogic, redistributed by Khadas in [khadas/utils](https://github.com/khadas/utils).
- v9 burning sequence ported from Khadas' `aml-flash-tool` script.
