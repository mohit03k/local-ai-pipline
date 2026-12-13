## Implementation

### **Model:** <u>Qwen2.5-vl 3B</u>

| Metric | Result |
|---|---:|
| Quantization | Q4_K_M |
| Total elapsed time | 16.3 s |
| Peak GPU memory observed (`nvidia-smi`) | 2844 MiB |

Run from the repository root with Ollama running and the Python `ollama` package installed:

```bash
ollama pull qwen2.5vl:3b
python src/vision/main.py
```

The script uses `invoice_small.png`, requests JSON fields, and prints the response,
output token count, completion reason, and elapsed time. Check the response against
the invoice below. Record peak VRAM separately with `nvidia-smi`; use
`ollama show qwen2.5vl:3b` to check the installed model's quantization.

- Tried running this model it took around 3gb vram usage, and failed to load the
  image [Invoice](./invoice-sample.png) so reduced the size using pillow and
  then it gave this JSON, which is correct and matches the details in invoice.

```json
{
  "company_name": "Sliced Invoices",
  "date": "January 25, 2016",
  "line_items": [
    {
      "description": "Web Design",
      "quantity": "1.00",
      "unit_price": "$85.00",
      "amount": "$85.00"
    }
  ],
  "subtotal": "85.00",
  "tax": "8.50",
  "total": "93.50"
}

```

### **Model:** <u>Moondream:1.8B</u>

- JSON mode failed: repetition loop, invented keys, JSON never closed.
- Only a caption-style prompt worked, with mostly wrong output.

| Field | Actual | moondream | Correct? |
|---|---|---|---|
| Company | Sliced Invoices | StedinVoes | No |
| Date | January 25, 2016 | January 25, 2016 | Yes |
| Total | $93.50 | $12,056.00 | No |
| Line items, subtotal, tax | present | not returned | No |

**Result: 1 of 5 correct** (Qwen: all correct). Time ~2.1 s, peak VRAM: 2174 MiB.

**Why:** only 1.8B parameters, a low-resolution image input, and hallucination (the total looks copied from the invoice number).

**Takeaway:** faster and lighter, but unusable for dense document extraction.
