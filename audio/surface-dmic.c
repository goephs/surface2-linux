// SPDX-License-Identifier: GPL-2.0-only
/* Surface 2 WM8962 digital microphone compatibility for its existing kernel.
 * The recovery-image codec init selects GPIO2=DMICCLK and GPIO5=DMICDAT.
 * WM8962 Rev4.4 p174 additionally requires the CLKOUT2 pin mux/divider/OE.
 * No board GPIO, regulator voltage, SYSCLK rate or playback route is changed.
 */
#include <linux/module.h>
#include <linux/i2c.h>
#include <linux/of.h>
#include <sound/soc.h>

static struct device *codec_dev;
static struct snd_soc_component *codec;
static bool pin_was_connected;
static const struct snd_soc_dapm_route mic_route = {
	"DMICDAT", NULL, "Digital Mic"
};
static struct register_setting {
	unsigned int reg, mask, value, saved;
} settings[] = {
	{ 0x201, 0xffff, 0x0013 }, /* GPIO2 function = DMICCLK */
	{ 0x204, 0xffff, 0x8014 }, /* GPIO5 input, function = DMICDAT */
	{ 0x07c, 0x0060, 0x0020 }, /* CLKOUT2_SEL = GPIO2 */
	{ 0x07d, 0x0002, 0x0000 }, /* CLKOUT2_DIV = 1 */
	{ 0x07e, 0x0008, 0x0008 }, /* CLKOUT2 output enabled */
};

static void restore_registers(void)
{
	int i;
	for (i = ARRAY_SIZE(settings) - 1; i >= 0; i--)
		if (snd_soc_component_update_bits(codec, settings[i].reg,
				settings[i].mask, settings[i].saved) < 0)
			pr_warn("surface-dmic: restore failed for register %x\n",
				settings[i].reg);
}

static int __init surface_dmic_start(void)
{
	struct snd_soc_dapm_context *dapm;
	int i, ret;

	if (!of_machine_is_compatible("microsoft,surface-2"))
		return -ENODEV;
	codec_dev = bus_find_device_by_name(&i2c_bus_type, NULL, "2-001a");
	if (!codec_dev)
		return -ENODEV;
	codec = snd_soc_lookup_component(codec_dev, NULL);
	if (!codec || !codec->card) {
		ret = -ENODEV;
		goto put;
	}
	/* The base driver enables software control before GPIO configuration. */
	ret = snd_soc_component_read(codec, 0x008);
	if (ret < 0 || !(ret & 0x0800)) {
		ret = -EOPNOTSUPP;
		goto put;
	}
	dapm = snd_soc_component_get_dapm(codec);
	pin_was_connected = snd_soc_dapm_get_pin_status(dapm, "DMICDAT");
	for (i = 0; i < ARRAY_SIZE(settings); i++) {
		ret = snd_soc_component_read(codec, settings[i].reg);
		if (ret < 0)
			goto put;
		settings[i].saved = ret;
	}
	for (i = 0; i < ARRAY_SIZE(settings); i++) {
		ret = snd_soc_component_update_bits(codec, settings[i].reg,
				settings[i].mask, settings[i].value);
		if (ret < 0)
			goto restore;
	}
	ret = snd_soc_dapm_add_routes(&codec->card->dapm, &mic_route, 1);
	if (ret)
		goto restore;
	ret = snd_soc_dapm_enable_pin(dapm, "DMICDAT");
	if (ret)
		goto unroute;
	ret = snd_soc_dapm_sync(dapm);
	if (ret)
		goto unroute;
	pr_info("surface-dmic: internal stereo digital microphone route ready\n");
	return 0;
unroute:
	snd_soc_dapm_del_routes(&codec->card->dapm, &mic_route, 1);
	if (!pin_was_connected)
		snd_soc_dapm_disable_pin(dapm, "DMICDAT");
	snd_soc_dapm_sync(dapm);
restore:
	restore_registers();
put:
	put_device(codec_dev);
	return ret;
}

static void __exit surface_dmic_stop(void)
{
	struct snd_soc_dapm_context *dapm = snd_soc_component_get_dapm(codec);
	snd_soc_dapm_del_routes(&codec->card->dapm, &mic_route, 1);
	if (!pin_was_connected)
		snd_soc_dapm_disable_pin(dapm, "DMICDAT");
	snd_soc_dapm_sync(dapm);
	restore_registers();
	put_device(codec_dev);
}
module_init(surface_dmic_start);
module_exit(surface_dmic_stop);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Surface 2 WM8962 internal digital microphone routing");
