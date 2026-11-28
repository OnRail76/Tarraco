SDCC ?= sdcc
IHX2SMS ?= $(DEVKITSMS)/tools/legacy/ihx2sms/Linux/ihx2sms
DEVKITSMS ?= ../devkitSMS
SMSLIB := $(DEVKITSMS)/SMSlib
CRT0 := $(DEVKITSMS)/crt0/crt0_sms.rel
PEEP := $(SMSLIB)/src/peep-rules.txt
OUT := build
ASSETS := ../proyecto/map.png ../proyecto/nave_mono.png \
	../proyecto/assets/ENEMIGOS/orbis_0.png \
	../proyecto/assets/ENEMIGOS/falx_0.png \
	../proyecto/assets/ENEMIGOS/titan_0.png \
	../proyecto/assets/ENEMIGOS/bastion_0.png \
	../proyecto/assets/NODRIZA/sprite.png

.PHONY: all clean assets
all: $(OUT)/TARRACO_MS.sms

$(OUT):
	mkdir -p $(OUT)

src/ms_assets.h: tools/convert_assets.py $(ASSETS)
	python3 tools/convert_assets.py --project ../proyecto --out src

assets: src/ms_assets.h

$(OUT)/TARRACO_MS.rel: src/main.c src/ms_assets.h | $(OUT)
	$(SDCC) -mz80 -I$(SMSLIB)/src --peep-file $(PEEP) -c $< -o $@

$(OUT)/TARRACO_MS.ihx: $(OUT)/TARRACO_MS.rel
	$(SDCC) -mz80 --no-std-crt0 --data-loc 0xC000 -o $@ $(CRT0) $(SMSLIB)/SMSlib.lib $<

$(OUT)/TARRACO_MS.sms: $(OUT)/TARRACO_MS.ihx
	$(IHX2SMS) $< $@
	python3 tools/fix_rom.py $@

clean:
	rm -rf $(OUT)
