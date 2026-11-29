import re
from collections import Counter

import torch
import torch.nn as nn
from torch.nn.utils.rnn import pack_padded_sequence, pad_packed_sequence

PAD, UNK = 0, 1
TOKEN_RE = re.compile(r"[a-z0-9]+(?:[-'][a-z0-9]+)*")


def tokenize(text):
    return TOKEN_RE.findall(str(text).lower())


def build_vocab(texts, min_freq=2):
    counts = Counter(tok for t in texts for tok in tokenize(t))
    vocab = {"<pad>": PAD, "<unk>": UNK}
    for tok, c in counts.most_common():
        if c >= min_freq:
            vocab[tok] = len(vocab)
    return vocab


def encode(text, vocab, max_len=128):
    ids = [vocab.get(t, UNK) for t in tokenize(text)[:max_len]]
    return ids or [UNK]  # pack_padded_sequence uzunluk 0'ı kabul etmez


class BiLSTMAttention(nn.Module):
    def __init__(self, vocab_size, emb_dim=200, hidden=128, dropout=0.3, num_classes=6, pad_idx=0):
        super().__init__()
        self.emb = nn.Embedding(vocab_size, emb_dim, padding_idx=pad_idx)
        self.drop = nn.Dropout(dropout)
        self.lstm = nn.LSTM(emb_dim, hidden, batch_first=True, bidirectional=True)
        self.W = nn.Linear(2 * hidden, 2 * hidden)
        self.v = nn.Linear(2 * hidden, 1, bias=False)
        self.fc = nn.Linear(2 * hidden, num_classes)

    def forward(self, ids, lengths):
        x = self.drop(self.emb(ids))
        packed = pack_padded_sequence(x, lengths.cpu(), batch_first=True, enforce_sorted=False)
        out, _ = self.lstm(packed)
        # total_length: attn şekli girdi T'siyle (B, T) aynı kalsın
        h, _ = pad_packed_sequence(out, batch_first=True, total_length=ids.size(1))
        score = self.v(torch.tanh(self.W(h))).squeeze(-1)
        mask = torch.arange(ids.size(1), device=ids.device)[None, :] >= lengths.to(ids.device)[:, None]
        attn = torch.softmax(score.masked_fill(mask, float("-inf")), dim=1)
        ctx = (attn.unsqueeze(-1) * h).sum(1)
        return self.fc(self.drop(ctx)), attn


def save_model(path, model, vocab, config):
    torch.save({"state_dict": model.state_dict(), "vocab": vocab, "config": config}, path)


def load_model(path, map_location="cpu"):
    # weights_only=False: vocab/config düz Python nesneleri, kendi ürettiğimiz dosya
    ck = torch.load(path, map_location=map_location, weights_only=False)
    cfg = ck["config"]
    model = BiLSTMAttention(len(ck["vocab"]), cfg["emb_dim"], cfg["hidden"], cfg["dropout"])
    model.load_state_dict(ck["state_dict"])
    return model.eval(), ck["vocab"], cfg


@torch.no_grad()
def predict(texts, model, vocab, max_len=128, device="cpu"):
    model.to(device).eval()
    seqs = [encode(t, vocab, max_len) for t in texts]
    lengths = torch.tensor([len(s) for s in seqs])
    ids = torch.zeros(len(seqs), int(lengths.max()), dtype=torch.long)
    for i, s in enumerate(seqs):
        ids[i, :len(s)] = torch.tensor(s)
    logits, attn = model(ids.to(device), lengths)
    probs = torch.softmax(logits, dim=1).cpu().numpy()
    attn = attn.cpu().numpy()
    tokens = [tokenize(t)[:max_len] or ["<unk>"] for t in texts]
    return probs, [attn[i, :len(s)] for i, s in enumerate(seqs)], tokens
