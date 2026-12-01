/* The top 128 KiB are reserved for keymaps and BLE settings. */
MEMORY
{
  FLASH : ORIGIN = 0x00000000, LENGTH = 896K
  RAM : ORIGIN = 0x20000000, LENGTH = 256K
}
