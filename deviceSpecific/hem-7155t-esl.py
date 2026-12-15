import datetime
import logging
import sys

logger = logging.getLogger("omblepy")

sys.path.append('..')
from sharedDriver import sharedDeviceDriverCode


class deviceSpecificDriver(sharedDeviceDriverCode):
    """
    HEM-7155T-ESL (sold as X4 Smart) with FE4A transport, firmware SI.S02.01.00.
    Unlike the legacy HEM-7155T driver, this variant exposes the 0xFE4A service with a
    single RX/TX channel pair, uses no unlock key (OS-level BLE bonding only) and stores
    both users' records in one shared region, tagged per record.
    Tested on hardware (HEM-7155T-ESL, firmware SI.S02.01.00): reads user 1 and user 2 records.
    Read-only driver: -n and -t are not implemented and are ignored (no EEPROM writes are issued).
    """
    parentService_UUID         = "0000fe4a-0000-1000-8000-00805f9b34fb"
    deviceRxChannelUUIDs       = ["49123040-aee8-11e1-a74d-0002a5d5c51b"]
    deviceTxChannelUUIDs       = ["db5b55e0-aee7-11e1-965e-0002a5d5c51b"]
    requiresUnlock             = False
    supportsPairing            = False
    supportsOsBondingOnly      = True  #OS-managed BLE bond only, no unlock key.

    deviceEndianess            = "little"
    recordByteSize             = 0x10
    transmissionBlockSize      = 0x10
    recordRegionStart          = 0x02E8  #shared by user 1 and user 2, 120 slots
    recordRegionEnd            = 0x0A58  #inclusive

    settingsReadAddress        = None
    settingsWriteAddress       = None
    settingsUnreadRecordsBytes = None
    settingsTimeSyncBytes      = None

    def deviceSpecific_ParseRecordFormat(self, singleRecordAsByteArray):
        if len(singleRecordAsByteArray) != self.recordByteSize:
            raise ValueError("unexpected record size")
        if singleRecordAsByteArray[13] not in (1, 2):
            raise ValueError("record slot is empty or has an invalid user tag")
        recordDict             = dict()
        recordDict["sys"]      = singleRecordAsByteArray[0] + 25
        recordDict["dia"]      = singleRecordAsByteArray[1]
        recordDict["bpm"]      = singleRecordAsByteArray[2]
        year                   = 2000 + (singleRecordAsByteArray[3] & 0x3F)
        flags1                 = singleRecordAsByteArray[4] | (singleRecordAsByteArray[5] << 8)
        flags2                 = singleRecordAsByteArray[6] | (singleRecordAsByteArray[7] << 8)
        hour                   = flags1 & 0x1F
        day                    = (flags1 >> 5) & 0x1F
        month                  = (flags1 >> 10) & 0x0F
        recordDict["ihb"]      = (flags1 >> 14) & 0x01
        recordDict["mov"]      = (flags1 >> 15) & 0x01
        second                 = min(flags2 & 0x3F, 59) #an all-ones second field marks an unset clock
        minute                 = (flags2 >> 6) & 0x3F
        if not (1 <= month <= 12 and 1 <= day <= 31 and hour <= 23 and minute <= 59):
            raise ValueError("record has an invalid timestamp")
        if not (60 <= recordDict["sys"] <= 260 and 30 <= recordDict["dia"] <= 200 and 30 <= recordDict["bpm"] <= 220):
            raise ValueError("record has implausible measurement values")
        recordDict["datetime"] = datetime.datetime(year, month, day, hour, minute, second)
        return recordDict

    def deviceSpecific_syncWithSystemTime(self):
        raise ValueError("Not supported for this FE4A variant.")

    async def getRecords(self, btobj, useUnreadCounter, syncTime):
        if useUnreadCounter:
            logger.warning("This FE4A variant is read-only; -n/--newRecOnly is not supported, reading all records.")
        if syncTime:
            logger.warning("This FE4A variant is read-only; -t/--timeSync is not supported, device clock is not changed.")
        allUserRecordsList = [[], []]
        await btobj.startTransmission()
        readError = False
        try:
            for address in range(self.recordRegionStart, self.recordRegionEnd + 1, self.recordByteSize):
                slot = await btobj.readContinuousEepromData(address, self.recordByteSize, self.recordByteSize)
                if slot == b'\xff' * self.recordByteSize:
                    continue #unwritten slot or refused read
                try:
                    recordDict = self.deviceSpecific_ParseRecordFormat(slot)
                except ValueError as err:
                    logger.warning(f"Error parsing record at address {hex(address)} data {bytes(slot).hex()}: {err}, ignoring this slot.")
                    continue
                allUserRecordsList[slot[13] - 1].append(recordDict)
        except Exception:
            readError = True
            raise
        finally:
            try:
                await btobj.endTransmission()
            except Exception as err:
                if not readError:
                    raise
                logger.warning(f"endTransmission failed: {err}")
        for userRecords in allUserRecordsList:
            userRecords.sort(key=lambda record: record["datetime"])
        logger.info(f"Read {len(allUserRecordsList[0])} records for user1 and {len(allUserRecordsList[1])} records for user2.")
        return allUserRecordsList
