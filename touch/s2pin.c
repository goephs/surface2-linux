// SPDX-License-Identifier: GPL-2.0-only
#include <linux/module.h>
#include <linux/gpio.h>
#include <linux/gpio/consumer.h>
#include <linux/workqueue.h>
static struct gpio_desc *pin;
static bool changed;
static void restore(struct work_struct *work)
{
 if(changed && gpiod_get_direction(pin)==0 && gpiod_get_raw_value_cansleep(pin)==1)
  gpiod_set_raw_value_cansleep(pin,0);
 changed=false;
 pr_info("s2pin: end raw=%d\n",gpiod_get_raw_value_cansleep(pin));
}
static DECLARE_DELAYED_WORK(timeout_work,restore);
static int __init start_test(void)
{
 pin=gpio_to_desc(108);
 if(!pin || !gpiod_is_active_low(pin) || gpiod_get_direction(pin)!=0) return -ENODEV;
 if(gpiod_get_raw_value_cansleep(pin)!=0) return -EBUSY;
 changed=true;
 gpiod_set_raw_value_cansleep(pin,1);
 schedule_delayed_work(&timeout_work,60*HZ);
 pr_info("s2pin: start raw=%d, restore after 60s\n",gpiod_get_raw_value_cansleep(pin));
 return 0;
}
static void __exit end_test(void) {
 cancel_delayed_work_sync(&timeout_work);
 if(changed) restore(NULL);
}
module_init(start_test);
module_exit(end_test);
MODULE_LICENSE("GPL");
