# Omblepy

Cli tool to read records from Omron Bluetooth-LE measurement instruments

## OS support

| operating system / hardware | supported | install instruction / comment |
|---|---|---|
| win10/11    | ✅ | install <a href="https://www.python.org/downloads/">python</a>, enable installer checkbox `add to path` <br> in cmd `pip install terminaltables bleak` |
| nixos25.10  | ✅ | in configuration.nix, set `hardware.bluetooth.enable = true;`. For temporary python shell:<br> `nix-shell -p python3.13 python313Packages.bleak python313Packages.terminaltables` |
| debian13    | ✅ | Install python and packages with `apt install python3.13` `pip3 install bleak terminaltables` |
| raspberry pi os <br>+ PI 4B / 5 | ✅ | see debian 13 for install instructions |
| raspberry pi os 13 <br>+ PI Zero W (bt 4.1) | ✅ | tested with the HEM-7342T driver (pairing and readout) on BlueZ 5.82, see debian 13 for install instructions. Headless: see the pairing agent note under Troubleshooting → Linux. |
| debian11/12 | ❓/❌ | unreliable, depends on bt-hardware / bluez-version if pairing will work. <br>Install python and packages with `apt install python3.12` `pip3 install bleak terminaltables` |
| mac         | ✅ | Instead of bluetooth mac address, specify UUID. Thanks to deviantintegral for adding support. |
| all os <br>+ esp32 | ✅ | bluetooth communication handled by esp32, bride via usb serial, see semi finished [esp32 bridge version](https://github.com/userx14/omblepy/tree/esp32bridge). |

## Usage
For the first time pairing process you need to use the -p flag and enable pairing mode by holding the bluetooth button until you see the blinking -P- in the display:
```
python ./omblepy.py -p -d HEM-7322T
```
Linux might start python2.X, use the correct command to launch a python3.X interpreter on your machine e.g. `python3`.
After the first connection the -p flag can be omitted, even when executing omblepy on a different device:
```
python ./omblepy.py -d HEM-7322T
```
### Pairing for Universal Blood Pressure Manager (UBPM)

If you preform this pairing for <a href="https://codeberg.org/LazyT/ubpm/">Universal Blood Pressure Manager (UBPM)</a>, just use one of the supported devices (e.g. `-d HEM-7322T`), even if your device model is different. As far as I know the pairing process is similar for all omron devices. If you use an unsupported device it is expected that the pairing will work and that the `-P- `on the display of the omron device will change to a small square. But the tool will crash further in the readout, because the data format / readout commands for the stored records are different. Nevertheless your omron device is now bound to the mac address of your pc and UBPM should work without mac address spoofing. <br>
If you see the message "Could not enter key programming mode." or "Failure to program new key." the pairing procedure did NOT work. Please see the troubleshooting section and if the problem persists please open an issue. <br>
Success is indicated by the message "Paired device successfully with new key".

### Flags table
| flag  | alternative long flag  | always required | required on first connection | potentially dangerous eeprom write | description | usage example |
| ----- | ----- | ----- | ----- | ----- | ----- | ----- |
| `-h`  | `--help`        | - | - | - | display help for all possible flags, similar to this table | `python3 ./omblepy.py -h` |
| `-d`  | `--device`      | ✔️ | ✔️ | - | select which device library will be loaded from [here](deviceSpecific) | `python3 ./omblepy.py -d HEM-7322T` |
| `-p`  | `--pair`        | ❌ | ✔️ | - | use to write pairing key on first connection with this pc | `python3 ./omblepy.py -d HEM-7322T -p` |
| `-m`  | `--mac`         | ❌ | ❌ | - | select omron devices mac and skip bluetooth scan and device selection dialog | `python3 ./omblepy.py -d HEM-7322T -m 11:22:33:44:55:66` |
| `-n`  | `--newRecOnly`  | ❌ | ❌ | ❗ | instead of downloading all records, check and update the "new records couter" and only transfer new records | `python3 ./omblepy.py -d HEM-7322T -n` |
| `-t`  | `--timeSync`    | ❌ | ❌ | ❗ | synchronize omron internal clock with system time | `python3 ./omblepy.py -d HEM-7322T -t` |
|       |`--loggerDebug`  | ❌ | ❌ | - | displays every ingoing and outgoing data for debugging purposes | `python3 ./omblepy.py -d HEM-7322T --loggerDebug` |

Potentially dangerous, refers to the possibility to mess up the calibration data for the pressure sensor, which is likely stored in the eeprom in the settings region.<br>
This is most important when you are trying to add support for a new device.

## Omron device support matrix

| device model | sold under name |  pairing | basic data readout | new record counter | time sync | contributors / testers / help by |
| ----- | ----- | ----- | ----- | ----- | ----- | ----- |
| [HEM-7143T](deviceSpecific/hem-7143t.py)   | X2 Smart                                        | n/a| ✔️ | ❌ | ❌ | iu3qez |
| [HEM-7150T](deviceSpecific/hem-7150t.py)   | BP7250                                           | ✔️ | ✔️ | ❓ | ❓ | Toei79, userx14  |
| [HEM-7155T](deviceSpecific/hem-7155t.py)   | M400 / M4 / X4 smart	                            | ✔️ | ✔️ | ✔️ | ✔️ | dromie, RobertWojtowicz, Nwanko |
| [HEM-7156T](deviceSpecific/hem-7156t.py)   |                                                  | ✔️ | ✔️ | ✔️ | ✔️ | fernandeshenrique15 |
| [HEM-7280T](deviceSpecific/hem-7280t.py)   | MIT5s Connect                                    | ❓ | ✔️ | ✔️ | ✔️ | atlastimed |
| [HEM-7322T](deviceSpecific/hem-7322t.py)   | M700 Intelli IT                                  | ✔️ | ✔️ | ✔️ | ✔️ | userx14 |
| [HEM-7342T](deviceSpecific/hem-7342t.py)   | BP7450 / BP7455CAN (REF HEM-7342T1)              | ✔️ | ✔️ | ❓ | ❓ | Toei79, userx14 |
| [HEM-7361T](deviceSpecific/hem-7361t.py)   | M500 Intelli IT / M7 Intelli IT                  | ✔️ | ✔️ | ✔️ | ✔️ | LazyT, userx14, zivanfi, RobertWojtowicz |
| [HEM-7380T](deviceSpecific/hem-7380t.py)   | X7 Smart AFib / M7 Intelli IT AFib / EOSL / EBK  | n/a| ✔️ | ❌ | ❌ | thiagoko, paolotax |
| [HEM-7381T](deviceSpecific/hem-7381t.py)   | BP7465 (US 10 Series)                            | n/a| ✔️ (user 1) | ❌ | ❌ | emperorpenguin24 |
| [HEM-7377T](deviceSpecific/hem-7377t.py)   | BP5360                                           | n/a| ✔️ | ❌ | ✔️ | ojermo |
| [HEM-7530T](deviceSpecific/hem-7530t.py)   | Omron Complete                                   | ✔️ | ✔️ (no EKG) | ❌ | ❌ | Toei79, userx14  |
| [HEM-7600T](deviceSpecific/hem-7600t.py)   | Omron Evolv                                      | ✔️ | ✔️ | ✔️ | ✔️ | vulcainman |
| [HEM-6232T](deviceSpecific/hem-6232t.py)   | RS7 Intelli IT                                   | ✔️ | ✔️ | ❓ | ❓ |  invertedburger |
| HEM-7188T                                  | Omron M2+ Connect                                | ❌ (encrypted traffic) | ❌ (encrypted, see issues) | ❌ | ❌ | | 
| HEM-7196T                                  | M4/X4 Connect AFib                               | ❌ (encrypted traffic) | ❌ (encrypted, see issues) | ❌ | ❌ | |

✔️=tested working, ❓=not tested , ❌=not supported yet <br>

Please open an issue if you can test a feature or an currently unsupported device. <br>
It is potentially dangerous to write to the eeprom on devices where the eeprom layout is unknown (see Flags table), <br>
since the calibration data for the pressure sensor is likeley also stored there.

## Troubleshooting
- Remove the pairing with the omron device using your os bluetooth dialog.
- Use a bluetooth chipset/dongle which supports at least bluetooth 4.2, better 5.0
- On the devices I had available for testing, win10 did always work, while ubuntu didn't work on some versions.
- If the pairing works and there is an error in the readout use the `--loggerDebug` flag and please open an issue.
- Windows specific
  - Do not use the CSR harmony stack (CSR 8510 based usb dongles), it is incompatible.
- Linux specific
  - Preferably test on a device with only one bluetooth adapter connected.
  - during `-p` pairing omblepy registers a temporary auto-accepting BlueZ pairing agent and requests bonding itself,
    so no desktop pairing dialog needs to be confirmed (helpful on minimal setups like sway/i3 where the dialog cannot be answered)
  - on non gui systems, if the built-in agent registration fails, open `bluetoothctl` in a second multiplexed terminal for the bluetooth pairing to work,
    for an automated solution see [this issue](https://github.com/userx14/omblepy/issues/25#issuecomment-2175493249)
  - On headless systems where nobody can answer the pairing prompt (see also [#22](https://github.com/userx14/omblepy/issues/22)), pairing fails even with `-P-` showing:
    `btmon` shows a `User Confirmation Request` that never gets a reply, omblepy logs `820f` for every key programming attempt, and the device disconnects (reason 0x13).
    A `NoInputNoOutput` agent from bluez-tools can answer it. It still asks "Authorize this device pairing (yes/no)?", so feed it `yes`:
    ```
    sudo apt install bluez-tools
    bluetoothctl remove XX:XX:XX:XX:XX:XX                                  # clear any half finished pairing
    tmux new -d -s agent 'yes yes | bt-agent -c NoInputNoOutput'           # registers itself as the default agent
    python3 ./omblepy.py -p -d HEM-7342T -m XX:XX:XX:XX:XX:XX              # right after holding the bt button until -P- blinks
    tmux kill-session -t agent                                             # stop it again, it accepts every pairing request
    ```
    PRs [#71](https://github.com/userx14/omblepy/pull/71) and [#72](https://github.com/userx14/omblepy/pull/72) aim to do this inside omblepy.
  - Restart the bluetooth stack `sudo systemctl restart bluetooth`.
  - Delete the bluetooth adapter cache with `sudo rm -r /var/lib/bluetooth/$yourBtCardMacAddress`.
  - If you have two bluetooth adapters in your system, open a second terminal alongside omblepy and use `bluetoothctl` to confirm pairing dialogs by typing `yes` when promped, some graphical interfaces will not show the pairing dialog for the second adapter.
  - When you are on ubuntu, install blueman, since it seems to be designed with multiple adapters in mind.
  - Try other versions of bluez, for me versions around bluez 5.55 worked best.

## Documentation
The general communication is handled in the first 250 lines of [omblepy.py](./omblepy.py).

### command types (bytes 1-3 of header):
PC -> omron device
 command type bytes | function | packet size
 --- | --- | ---
`0000` | start of transmission / read device id from eeprom | 0x08 bytes with checksum
`0100` | read data from eeprom | 0x08 bytes with checksum
`01c0` | write data to eeprom | 0x08 bytes + sizeof(data to write)
`0f00` | end of transmission | 0x08 bytes

omron device -> PC
response type bytes | function | packet size
 --- | --- | ---
`8000` | response start transmission | 0x18 bytes with checksum
`8100` | response read data | 0x08 bytes + sizeof(attached data read from eeprom)
`81c0` | response write data | same size as corresponding write command
`8f00` | response end transmission | 0x08 bytes

### Packet header for reads:
Example message sent to request a read of 0x26 bytes starting from address 0x0260:
messagelength | command type      | start address | readsize | padding     | crc, such that all bytes xored = 0
---           | ---               | ---           | ---      | ---         | ---
0x08          | 0x0100            | 0x0260        | 0x26     | 0x00        | 0x4d

## Related Projects
A huge thank you goes to LazyT and his <a href=https://codeberg.org/LazyT/ubpm>UBPM project</a>
which provided extremely usefull insight how the reception with multiple bluetooth channels works.

The <a href=https://github.com/RobertWojtowicz/export2garmin>export2garmin</a> project
can be used to import the data from the omron device into Garmin Connect.

The USB communication of selected omron medical equipment is implemented by <a href=https://github.com/openyou/libomron>libomron</a>
and shares some similarities with the bluetooth communication.

A related project provides a Home Assistant plugin for ESP32: <a href="https://github.com/eigger/hass-omron">hass-omron</a>.
