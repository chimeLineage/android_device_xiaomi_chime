#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

import re

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
    'device/xiaomi/chime',
    'hardware/qcom-caf/common/libqti-perfd-client',
    'hardware/qcom-caf/sm8250',
    'hardware/qcom-caf/wlan',
    'vendor/qcom/opensource/display',
    'vendor/qcom/opensource/commonsys/display',
    'vendor/qcom/opensource/commonsys-intf/display',
    'vendor/qcom/opensource/dataservices',
    'hardware/xiaomi',
]

def lib_fixup_vendor_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'vendor' else None

lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    (   'com.qualcomm.qti.dpm.api@1.0',
        'libmmosal',
        'vendor.qti.hardware.fm@1.0',
        'vendor.qti.hardware.wifidisplaysession@1.0',
        'vendor.qti.imsrtpservice@3.0',
    ): lib_fixup_vendor_suffix,
}

def gpu_floor_check(ctx, file, file_path, *args, **kwargs):
    # A newer stock file with other formatting would make the regex match nothing and
    # drop the GPU floor without a word; stop the extraction instead.
    with open(file_path, 'r', encoding='utf-8') as f:
        found = len(re.findall(r'Id="0x00001080" Type="[12]" Enable="true" Target="bengal"'
                               r'\s+Resources="[^"]*, 0x42804000, 2"', f.read()))
    if found != 2:
        raise ValueError(f'{file_path}: GPU floor in {found} bengal scroll boosts, expected 2')


blob_fixups: blob_fixups_user_type = {
    # As in pro1x lineage-24.0:
    'system_ext/lib64/lib-imsvideocodec.so': blob_fixup()
        .add_needed('libgui_shim.so'),
    'vendor/lib64/hw/camera.qcom.so': blob_fixup()
        .add_needed('libcamera_metadata_shim.so'),

    'vendor/lib64/camera/components/com.qti.node.mialgocontrol.so': blob_fixup()
        .strip_debug_sections()
        .add_needed('libpiex_shim.so'),

    ('vendor/lib64/mediadrm/libwvdrmengine.so',
     'vendor/lib64/libwvhidl.so',
     'vendor/lib/mediadrm/libwvdrmengine.so',): blob_fixup()
        .replace_needed('libcrypto.so', 'libcrypto-v33.so'),

    'vendor/lib64/vendor.qti.hardware.camera.postproc@1.0-service-impl.so': blob_fixup()
        .sig_replace('13 0A 00 94', '1F 20 03 D5'),

    ('vendor/lib64/hw/fingerprint.fpc.default.so',
     'vendor/lib64/hw/focal_fingerprint.focal.default.so',
     'vendor/lib64/hw/gf_fingerprint.goodix.default.so',): blob_fixup()
        .fix_soname(),

    ('vendor/lib64/libalLDC.so',
     'vendor/lib64/libalhLDC.so'): blob_fixup()
        .clear_symbol_version('AHardwareBuffer_allocate')
        .clear_symbol_version('AHardwareBuffer_describe')
        .clear_symbol_version('AHardwareBuffer_lock')
        .clear_symbol_version('AHardwareBuffer_release')
        .clear_symbol_version('AHardwareBuffer_unlock'),

    ('vendor/lib/libmmcamera_faceproc.so'): blob_fixup()
        .clear_symbol_version('__aeabi_memcpy')
        .clear_symbol_version('__aeabi_memset')
        .clear_symbol_version('__gnu_Unwind_Find_exidx'),

    'vendor/lib64/libgoodixhwfingerprint.so': blob_fixup()
        .replace_needed('libvendor.goodix.hardware.biometrics.fingerprint@2.1.so', 'vendor.goodix.hardware.biometrics.fingerprint@2.1.so'),

    'vendor/lib64/libdpps.so': blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v34.so'),

    # Bengal's scroll boost (hint 0x1080, vertical and horizontal) raises CPU and DDR but
    # not the GPU, so the GPU governor leaves it at 320 MHz while frames take 22 ms of GPU
    # and a third of the scroll frames jank. QTI adds GPU_MIN_POWER_LEVEL to the same hint
    # for khaje; doing it for bengal takes Settings scroll jank from 35.6% to ~3%. The floor
    # only holds while the user touches the screen (the power HAL keeps the hint until the
    # display goes idle). Measured on the phone in android-roms chime/medicoes/ab-adreno-D*.
    'vendor/etc/perf/perfboostsconfig.xml': blob_fixup()
        .regex_replace(r'(Id="0x00001080" Type="[12]" Enable="true" Target="bengal"\s+Resources="(?![^"]*0x42804000)[^"]*)"',
                       r'\1, 0x42804000, 2"')
        .call(gpu_floor_check),
}  # fmt: skip

module = ExtractUtilsModule(
    'chime',
    'xiaomi',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()

