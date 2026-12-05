[![make.fun · u-mfnakmal-funniest-screenshot-on-your-phone-69321c41](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![rank](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/huahhhas/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/rank.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![reward](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/huahhhas/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/reward.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)

# Funniest Screenshot On Your Phone

A Python program (standard library only) that draws a funny phone lock
screen and writes it as one 1024x1024 PNG to `$MAKEFUN_OUTPUT_DIR/entry.png`.

The screenshot: it is 9:41 on Saturday, December 6, battery nearly dead, and
the lock screen is stacked with notifications. Mum has told the whole family
you are a doctor now and warns you not to mess it up at dinner. Dad says to
ignore her — you are a lawyer, a rich one. Your bank says you have $1.87 left.
And the calendar reminds you family dinner is TODAY at 6:00 PM. Good luck.

Run it with:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

It prints the output path, size, and sha256, and exits non-zero if the PNG
fails its own gate (wrong dimensions or over the 1 MiB cap).
