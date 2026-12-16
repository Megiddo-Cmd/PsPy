"""Small MIPS assembly emitter used as the first PSP code-generation step."""
from .frontend import Call


def module_stub(module_name: str = "PsPy", message: str = "Hello from PsPy!") -> str:
    name = module_name[:27].replace('"', "'")
    escaped = message.replace('\\', '\\\\').replace('"', '\\"')
    return f'''\n.set noreorder\n.set nomacro\n\n.section .rodata\nmessage:\n    .asciiz "{escaped}"\n\n.section .rodata.sceModuleInfo, "a"\n    .align 2\nmodule_info:\n    .half 0x1000\n    .half 0\n    .word 0\n    .byte 0x00, 0x00, 0x00, 0x00\n    .ascii "{name:<27}"\n    .word 0\n    .word 0, 0, 0, 0\n\n.text\n.align 2\n.globl main\n.ent main\nmain:\n    addiu $sp, $sp, -16\n    sw $ra, 12($sp)\n    li $v0, 0\n    lw $ra, 12($sp)\n    addiu $sp, $sp, 16\n    jr $ra\n    nop\n.end main\n'''.lstrip()


def calls_to_comments(calls: tuple[Call, ...]) -> str:
    lines = ["# PsPy restricted frontend output"]
    lines.extend(f"# line {call.line}: p.{call.name}({', '.join(repr(value) for value in call.arguments)})" for call in calls)
    return "\n".join(lines) + "\n"
