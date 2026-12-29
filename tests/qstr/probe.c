#if defined(NO_QSTR) && PROBE && PROBE_LIST && PROBE_SECOND
MP_REGISTER_MODULE(MP_QSTR_SeeedProbe, seeed_probe_module);
MP_REGISTER_ROOT_POINTER(void *seeed_probe_root);
MP_COMPRESSED_ROM_TEXT("probe message")
#endif

int seeed_probe;
