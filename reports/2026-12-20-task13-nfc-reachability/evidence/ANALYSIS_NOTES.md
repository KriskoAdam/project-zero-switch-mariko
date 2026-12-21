# NFC main NSO — independent analysis evidence (Task 13), 2026-12-20
## artifact
extracted from Firmware.23.6.0.zip NCA 183166177cd0bf2a516c61a2e3293238.nca (in-zip, 852992 B)
main NSO sha256 50cb974c4be63a09d3459b34dd1fa1e306c3bd550f38c77695bc8f03a41e95a6  VERIFIED == Phase1/Task5/NU1-manifest
main.npdm sha256 ae62f362d7834ed14143a1d52dd834c899d96fd1808a851d6c40ae4ff4a907db  VERIFIED
key: key_area_key_application_16 ; NSO build_id b2627a5faa8cc4da81b8a43694558e8fbbd39bf2...
segs: text mem_off=0x0 size=0xb6954 ; ro 0xb7000/0x40d6c ; data 0xf8000/0x9468
## copy-path guards (my own capstone disasm — matches Phase1 & Task5)
func 0x5d5d0..0x5d6a0
  0x5d5d0  sub sp, sp, #0x40
  0x5d5d4  stp x29, x30, [sp, #0x10]
  0x5d5d8  stp x22, x21, [sp, #0x20]
  0x5d5dc  stp x20, x19, [sp, #0x30]
  0x5d5e0  add x29, sp, #0x10
  0x5d5e4  mov w21, #0x827f
  0x5d5e8  cbz x1, #0x5d600
  0x5d5ec  mov x20, x2
  0x5d5f0  cbz x2, #0x5d600
  0x5d5f4  cmp x20, #0xd8
  0x5d5f8  b.ls #0x5d618
  0x5d5fc  mov w21, #0x887f
  0x5d600  mov w0, w21
## dispatch edge (NEW)
vtable 0xfbd50 (RELR-relocated): [0xfbd58]->0x57160 [0xfbd60]->0x57190 [0xfbd68]->0x587d0
0x57160 = SF dispatch stub: sets vtable, ldr x0,[x0,#0x10]; ldr x8,[x0]; ldr x1,[x8,#8]; br x1
reach (direct bl/tail-b): vtable->0x57160 block->0x574c0->0x57670->{0x5d5d0,0x5d6a0,0x5d900}
0x577c0: bl 0x57670 (gate); on pass ldr x0,[x19,#0x10]; x1=caller ptr; x2=caller len; bl 0x5d5d0; state:=1
0x57850: bl 0x57670 (gate); x1=caller descriptor; bl 0x5d6a0; state:=3
0x5d540 output copy gates: [x23+0x6c]==1 && [x23+0x2ac]&2 && [x23+0x353]&1 ; csel min(len,0xd8)
