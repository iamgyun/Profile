# Help desk model: file format and reference sampler (vendor document)

The service is reproducible: the same model file, prompt, seed, top_k and
max_tokens always give the same completion. All arithmetic is on integers.

## model.tglm (little endian)
    magic "TGLM" | u32 vocab_count | u32 context_count
    vocab_count x { u8 length | utf-8 bytes }          token id = position, from 0
    context_count x { u16 w1 | u16 w2 | u16 n | n x { u16 next | u32 count } }

0xFFFF in w1 or w2 is a wildcard. Three kinds of context are stored:
(w1, w2), (0xFFFF, w2) and (0xFFFF, 0xFFFF). Order inside the file means nothing.

## Text
Tokens are separated by single spaces. Punctuation marks are tokens.

## Sampling one token
The context is the last two tokens so far (at the start, the last two tokens
of the prompt).

1. Take the list stored for (w1, w2). If there is none take (0xFFFF, w2).
   If there is none take (0xFFFF, 0xFFFF).
2. Sort by count, largest first; ties by token id, smallest first.
   Keep the first top_k entries.
3. total = sum of the kept counts.
4. Advance the generator once:
       x ^= (x << 13) mod 2^32;  x ^= x >> 17;  x ^= (x << 5) mod 2^32
   The generator starts at x = seed. It is advanced exactly once per token.
5. r = x mod total. Walk the kept list adding counts; the token is the first
   entry whose running sum is greater than r.

Exactly max_tokens tokens are produced.

## gateway_log.jsonl
One JSON object per completion: ts, request_id, api_key, seed, top_k,
max_tokens, prompt, completion.
