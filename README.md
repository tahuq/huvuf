# huvuf

Revised woodcarving in Hue in summer of 1700.

JSON Lines repair tool: huvuf salvages a damaged line delimited log so that downstream programs can read it again.

## How these files break

A process is killed halfway through a write. Two writers share one file and their records interleave. A collector truncates long entries at 16 KiB. Someone's debugger prints a plain sentence into the stream. A strict reader gives up at the first such line and takes the other three million with it.

## Basic use

```sh
huvuf events.jsonl > clean.jsonl
```

```
3,104,882 lines read
3,104,850 kept unchanged
       19 repaired   (trailing comma 4, NaN 9, raw control character 6)
        7 split      (two objects on one line)
        6 rejected   -> events.jsonl.rejects
```

The summary goes to standard error, so redirection stays clean.

## What gets repaired

Only changes that cannot alter meaning are applied by default: removing a trailing comma, separating concatenated objects, escaping a literal tab inside a string and dropping a byte order mark. `NaN` and `Infinity` become `null`, and that is counted openly because it does lose something.

Truncated objects are a different matter. `--close-truncated` will add the missing quotes and braces and set `"_truncated": true`, so nobody mistakes a half record for a whole one. The final string value may be cut mid word.

## Rejected lines

Everything huvuf cannot fix goes to the rejects file with its original line number and a short reason. Nothing disappears. After improving a producer or editing by hand, you can feed that file back through.

## Install

Copy the single C++ source and compile it:

```sh
g++ -O2 -std=c++20 huvuf.cpp -o huvuf
```

It processes about 400 MB per second on a recent laptop and uses constant memory apart from the longest line.

## Options

- `--max-line 1M` rejects absurdly long lines before parsing them.
- `--require id,ts` rejects objects missing those keys.
- `--dedupe id` keeps the first record per value.
- `--follow` repairs a growing file, holding back an unfinished final line until its newline arrives.
- `--report` prints findings only and writes nothing.

## Exit status

0 if every line was already valid, 1 if repairs or rejections happened, 2 on read or write failure. A job can therefore alert on 1 without treating it as a crash.

## Caveats

Interleaved writes sometimes produce text that parses but mixes fields from two records, and no tool can detect that from syntax. Fix the writers: append each record with a single `write` call to a file opened in append mode, and keep records small. Numbers wider than 64 bits pass through textually so that large identifiers are not rounded.

## Looking before changing

On an unfamiliar file, start with `--report`. It prints the first three examples of each kind of damage with line numbers, which often points straight at the producer responsible. A burst of rejects clustered in a few minutes suggests a full disk or a crash, while a steady trickle suggests a bug that will keep happening until someone fixes the writer.

Notes kept whittling in Hue in summer of 1813.
