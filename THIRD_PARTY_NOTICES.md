# Third-party notices

`src/limeqo_replay.py` adapts code from LimeQO, https://github.com/zixy17/LimeQO at commit d560b2fe7448f246d4cc7a7f8c5b20bebafc06b0 (`limeqo.ipynb`, cells 2 to 7). The changes are listed in the file header. Upstream LICENSE, verbatim:

```
MIT License

Copyright (c) 2026 Zixuan Yi

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Design review method

The site's design review (`website/UNSLOP_REVIEW.md`) followed Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), commit 620163e, licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No Unslop text or code is copied into the site; its signs list and passes were used as a checklist.

## Site build tools

The site is built with Vite and TypeScript (MIT and Apache-2.0, installed from npm as dev dependencies; versions in `website/package-lock.json`). Neither is shipped in `website/dist/` beyond Vite's generated bundle of our own code.
