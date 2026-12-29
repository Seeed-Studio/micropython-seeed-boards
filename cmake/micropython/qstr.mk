# py.mk defines the preprocessing recipe inline. Replace that one recipe,
# retaining its prerequisites and the upstream incremental extraction rules.
TOUCH := cmake -E touch
QSTR_PP := $(ROOT)/tools/micropython/makeqstrpp.py
$(HEADER_BUILD)/qstrdefs.generated.h: $(QSTR_PP)
	$(ECHO) "GEN $@"
	$(Q)$(PYTHON) $(QSTR_PP) $(CC) $(HEADER_BUILD)/qstrdefs.preprocessed.h $(CFLAGS) -- $(PY_QSTR_DEFS) $(QSTR_DEFS) $(QSTR_DEFS_COLLECTED)
	$(Q)$(PYTHON) $(PY_SRC)/makeqstrdata.py $(HEADER_BUILD)/qstrdefs.preprocessed.h > $@
