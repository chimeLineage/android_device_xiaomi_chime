#
# Copyright (C) 2022 The LineageOS Project
#
# SPDX-License-Identifier: Apache-2.0
#

# Inherit from those products. Most specific first.
# 64-bit apps only. The 2nd arch stays for the vendor services that are
# still 32-bit: OMX (hardware video) and ssgqmigd.
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit_only.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)

# No pay-TV tuner, so no HIDL CAS service. base_vendor.mk reads this and is
# imported (via full_base_telephony.mk) before device.mk, so it lives here.
TARGET_REQUIRES_HIDL_CAS_HAL := false

# Inherit from chime device
$(call inherit-product, device/xiaomi/chime/device.mk)

# Inherit some common Lineage stuff.
$(call inherit-product, vendor/lineage/config/common_full_phone.mk)

# Device identifier. This must come after all inclusions.
PRODUCT_NAME := lineage_chime
PRODUCT_DEVICE := chime
PRODUCT_BRAND := Xiaomi
PRODUCT_MODEL := SM6115
PRODUCT_MANUFACTURER := Xiaomi

PRODUCT_GMS_CLIENTID_BASE := android-xiaomi

# Boot animation
TARGET_BOOT_ANIMATION_RES := 1080
TARGET_SCREEN_HEIGHT := 2400
TARGET_SCREEN_WIDTH := 1080

TARGET_FACE_UNLOCK_SUPPORTED := true

#TARGET_ENABLE_BLUR := false

# Set to true for building a ROM without GAPPS
# Set to false for building a ROM with GAPPS included
