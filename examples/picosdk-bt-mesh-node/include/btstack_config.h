#include "btstack_config_common.h"

// Bluetooth Mesh node (pico_btstack_mesh), settings as in BTstack's port/libusb/btstack_config.h.
// ENABLE_MESH itself is set by the build (PIO_USE_BTSTACK_MESH), like in CMake.
#define ENABLE_MESH_ADV_BEARER
#define ENABLE_MESH_GATT_BEARER
#define ENABLE_MESH_PB_ADV
#define ENABLE_MESH_PB_GATT
#define ENABLE_MESH_PROXY_SERVER
// pico_btstack_mesh always compiles the provisioner role too (provisioning_provisioner.c needs it)
#define ENABLE_MESH_PROVISIONER

#define MAX_NR_MESH_SUBNETS            2
#define MAX_NR_MESH_TRANSPORT_KEYS    16
#define MAX_NR_MESH_VIRTUAL_ADDRESSES 16
// allow for one NetKey update
#define MAX_NR_MESH_NETWORK_KEYS      (MAX_NR_MESH_SUBNETS+1)
