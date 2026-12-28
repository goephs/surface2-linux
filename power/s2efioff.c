// SPDX-License-Identifier: GPL-2.0-only
#include <linux/module.h>
#include <linux/efi.h>
#include <linux/of.h>
#include <linux/reboot.h>

static bool armed;
module_param(armed, bool, 0400);

static void s2_off(struct power_off_data *data)
{
	if (!armed)
		return;
	pr_emerg("s2efioff: requesting EFI_RESET_SHUTDOWN\n");
	efi.reset_system(EFI_RESET_SHUTDOWN, EFI_SUCCESS, 0, NULL);
	pr_emerg("s2efioff: EFI returned, continuing to platform handlers\n");
}

static struct sys_off_handler s2_handler = {
	.power_off_cb = s2_off,
	.power_off_priority = POWEROFF_PRIO_FIRMWARE + 1,
	.power_off_chaining_allowed = true,
};

static int __init s2_start(void)
{
	int rc;
	if (!of_machine_is_compatible("microsoft,surface-2") ||
	    !efi_enabled(EFI_RUNTIME_SERVICES) ||
	    !efi_rt_services_supported(EFI_RT_SUPPORTED_RESET_SYSTEM) ||
	    !efi.reset_system)
		return -ENODEV;
	rc = register_sys_off_handler(&s2_handler);
	pr_info("s2efioff: register=%d armed=%d priority=%d\n", rc, armed,
		s2_handler.power_off_priority);
	return rc;
}

static void __exit s2_stop(void)
{
	int rc = unregister_sys_off_handler(&s2_handler);
	pr_info("s2efioff: unregister=%d\n", rc);
}
module_init(s2_start);
module_exit(s2_stop);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Surface 2 build 44 experimental EFI power-off handler");
