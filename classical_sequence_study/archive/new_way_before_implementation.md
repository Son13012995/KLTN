# Kế hoạch kỹ thuật: QSR Sequence Models thay Histogram

> Mục tiêu: Giữ nguyên pipeline QSR graphlet của Duckworth 2017, thay duy nhất bước
> "đếm → histogram" bằng mô hình có nhớ thứ tự thời gian.

---

## Vấn đề gốc rễ (tại sao đây là khoảng trống thực)

Duckworth 2017 — và toàn bộ V7 của bạn — làm mất thứ tự thời gian tại bước này:

```
graphlet sequence:  [g5, g3, g5, g12, g3, g3]
                              ↓ histogram
histogram:          [g3=3, g5=2, g12=1, ...]
```

Hệ quả: "pha trà → rửa tay" và "rửa tay → pha trà" cho cùng một vector.
V4/V5 đã thử nhưng chưa thành công vì dùng cơ chế chưa phù hợp.

> [!IMPORTANT]
> **Điểm tính mới của bạn**: Sử dụng cùng QSR graphlets của Duckworth nhưng mô hình hóa
> chuỗi theo thứ tự thay vì bag-of-words. Đây là đóng góp trực tiếp trả lời
> limitation mà chính Duckworth đề cập trong thesis (Ch.8.3).

---

## Phương án A — TF-IDF + n-gram (dễ nhất, 2–3 ngày)

### Ý tưởng
Thay vì đếm đơn lẻ từng graphword, đếm **chuỗi liên tiếp** (bigrams, trigrams).

```
sequence:  [g5, g3, g12, g3]
unigrams:  g5=1, g3=2, g12=1
bigrams:   (g5,g3)=1, (g3,g12)=1, (g12,g3)=1
```

### Lý do đây là mới so với Duckworth
Duckworth dùng graphlet *trong từng bước thời gian* — đây là cấu trúc không gian cục bộ.
n-gram *qua các bước* nắm bắt chuyển tiếp tuần tự giữa các cấu hình quan hệ.

### Code (có thể chạy ngay trên graphlet sequences đã có)

```python
from collections import Counter
from itertools import islice
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

def extract_ngrams(graphlet_sequence: list, n: int) -> list:
    """Trích n-gram từ chuỗi graphlet IDs."""
    return [tuple(graphlet_sequence[i:i+n])
            for i in range(len(graphlet_sequence) - n + 1)]

def clip_to_ngram_string(graphlet_sequence: list, n_max: int = 2) -> str:
    """Chuyển clip thành 'văn bản' gồm unigrams + bigrams."""
    tokens = []
    for n in range(1, n_max + 1):
        for gram in extract_ngrams(graphlet_sequence, n):
            tokens.append("_".join(str(g) for g in gram))
    return " ".join(tokens)

# Chạy trên dữ liệu đã có
# graphlet_sequences: list of lists (mỗi clip là một list graphlet ID theo thứ tự)
corpus = [clip_to_ngram_string(seq, n_max=2) for seq in graphlet_sequences]

vectorizer = TfidfVectorizer(min_df=6, sublinear_tf=True)
X_ngram = vectorizer.fit_transform(corpus)

# Sau đó dùng cùng spectral clustering của V7
from sklearn.cluster import SpectralClustering
sc = SpectralClustering(n_clusters=11, affinity='nearest_neighbors',
                        n_neighbors=23, assign_labels='kmeans', random_state=101)
labels = sc.fit_predict(X_ngram.toarray())
```

### Baseline comparison
| Pipeline | Biểu diễn | Clustering |
|---|---|---|
| Duckworth 2017 | Graphlet histogram + LDA | LDA topics |
| V7 (bạn) | Graphlet TF-IDF | Spectral |
| **Mới A** | **Graphlet bigram TF-IDF** | Spectral |

---

## Phương án B — Temporal Autoencoder trên chuỗi graphlet (trung bình, 1–2 tuần)

### Ý tưởng
Học embedding có nhớ thứ tự bằng **GRU/LSTM autoencoder** trên chuỗi graphlet.
Đây là phiên bản đúng của cái contrastive đã thất bại — thất bại vì bỏ thứ tự.

```
input:   [g5, g3, g12, g3, g5]  (embedding lookup cho mỗi graphword)
encoder: GRU → hidden state h   (tóm tắt có nhớ thứ tự)
decoder: GRU giải mã lại chuỗi từ h
loss:    reconstruction loss của chuỗi
```

### Kiến trúc cụ thể

```python
import torch
import torch.nn as nn

class GraphletSeqAE(nn.Module):
    def __init__(self, vocab_size: int, embed_dim: int = 32,
                 hidden_dim: int = 64, latent_dim: int = 32):
        super().__init__()
        # Embedding cho từng graphword (|V|=2875 sau lọc df>=6)
        self.embed = nn.Embedding(vocab_size + 1, embed_dim, padding_idx=0)

        # Encoder: GRU hai chiều → latent
        self.encoder_gru = nn.GRU(embed_dim, hidden_dim,
                                   batch_first=True, bidirectional=True)
        self.to_latent = nn.Linear(hidden_dim * 2, latent_dim)

        # Decoder: latent → GRU → reconstruct
        self.from_latent = nn.Linear(latent_dim, hidden_dim)
        self.decoder_gru = nn.GRU(embed_dim, hidden_dim, batch_first=True)
        self.to_logits = nn.Linear(hidden_dim, vocab_size + 1)

    def encode(self, x):
        # x: (B, T) — sequences of graphword IDs, padded
        emb = self.embed(x)                          # (B, T, embed_dim)
        _, h = self.encoder_gru(emb)                 # h: (2, B, hidden)
        h = torch.cat([h[0], h[1]], dim=-1)          # (B, hidden*2)
        return self.to_latent(h)                     # (B, latent_dim)

    def decode(self, z, target_len: int, teacher_forcing=None):
        h = self.from_latent(z).unsqueeze(0)         # (1, B, hidden)
        # Dùng <SOS> token = vocab_size làm đầu vào đầu tiên
        B = z.size(0)
        inp = torch.full((B, 1), self.to_logits.out_features - 1,
                         dtype=torch.long, device=z.device)
        outputs = []
        for t in range(target_len):
            emb = self.embed(inp)
            out, h = self.decoder_gru(emb, h)
            logit = self.to_logits(out.squeeze(1))   # (B, vocab)
            outputs.append(logit)
            if teacher_forcing is not None:
                inp = teacher_forcing[:, t:t+1]
            else:
                inp = logit.argmax(dim=-1, keepdim=True)
        return torch.stack(outputs, dim=1)            # (B, T, vocab)

    def forward(self, x):
        z = self.encode(x)
        logits = self.decode(z, x.size(1), teacher_forcing=x)
        return z, logits
```

### Training loop

```python
from torch.nn.utils.rnn import pad_sequence

def train_graphlet_seq_ae(sequences, vocab_size, epochs=50,
                           batch_size=32, latent_dim=32, seed=101):
    torch.manual_seed(seed)
    model = GraphletSeqAE(vocab_size, latent_dim=latent_dim)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3,
                                   weight_decay=1e-4)
    criterion = nn.CrossEntropyLoss(ignore_index=0)  # ignore padding

    # sequences: list of 1D tensors (graphword IDs)
    dataset = sequences
    for epoch in range(epochs):
        indices = torch.randperm(len(dataset))
        total_loss = 0
        for i in range(0, len(dataset), batch_size):
            batch_idx = indices[i:i+batch_size]
            batch = [dataset[j] for j in batch_idx]
            # Pad sequences
            x = pad_sequence(batch, batch_first=True, padding_value=0)
            optimizer.zero_grad()
            z, logits = model(x)
            # logits: (B, T, vocab) — predict x shifted
            loss = criterion(logits[:, :-1].reshape(-1, vocab_size + 1),
                             x[:, 1:].reshape(-1))
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            total_loss += loss.item()
        if (epoch + 1) % 10 == 0:
            print(f"Epoch {epoch+1}: loss={total_loss/len(dataset):.4f}")

    # Trích embeddings cho tất cả clips
    model.eval()
    with torch.no_grad():
        all_z = []
        for seq in sequences:
            x = seq.unsqueeze(0)
            z = model.encode(x)
            all_z.append(z.squeeze(0).numpy())
    return model, np.stack(all_z)  # (N_clips, latent_dim)
```

---

## Phương án C — Masked Graphlet Prediction (khó nhất, mới nhất, 2–3 tuần)

### Ý tưởng
Lấy cảm hứng từ BERT/MAE: **che ngẫu nhiên một số bước thời gian** trong chuỗi graphlet,
dùng Transformer encoder để tái tạo phần bị che.
Đây là tự giám sát có ý nghĩa nhất cho chuỗi thời gian.

```
input:   [g5, [MASK], g12, [MASK], g5]
encoder: Transformer → contextual embeddings
output:  dự đoán graphword tại vị trí bị che
loss:    cross-entropy trên masked positions
```

### Tại sao khác contrastive đã thất bại
- Contrastive đã làm: mask ngẫu nhiên **chiều của histogram** (không có ý nghĩa hình học)
- Phương án C: mask **bước thời gian** (có ý nghĩa: "đoán hoạt động đang xảy ra")
- → Augmentation có ý nghĩa với bài toán

```python
class GraphletMaskTransformer(nn.Module):
    def __init__(self, vocab_size, embed_dim=64, nhead=4,
                 num_layers=2, latent_dim=32, mask_prob=0.15):
        super().__init__()
        self.mask_prob = mask_prob
        self.mask_token_id = vocab_size + 1
        self.embed = nn.Embedding(vocab_size + 2, embed_dim, padding_idx=0)

        encoder_layer = nn.TransformerEncoderLayer(
            d_model=embed_dim, nhead=nhead,
            dim_feedforward=embed_dim * 4, batch_first=True)
        self.transformer = nn.TransformerEncoder(encoder_layer,
                                                  num_layers=num_layers)
        self.to_latent = nn.Linear(embed_dim, latent_dim)
        self.classifier = nn.Linear(embed_dim, vocab_size + 1)

    def forward(self, x, training=True):
        mask_positions = None
        if training:
            # Tạo mask ngẫu nhiên trên bước thời gian
            prob = torch.rand_like(x, dtype=torch.float)
            mask_positions = (prob < self.mask_prob) & (x != 0)
            x_masked = x.clone()
            x_masked[mask_positions] = self.mask_token_id
        else:
            x_masked = x

        emb = self.embed(x_masked)
        # Positional encoding đơn giản
        T = emb.size(1)
        pos = torch.arange(T, device=x.device).unsqueeze(0)
        pos_emb = self.embed(pos.clamp(max=self.embed.num_embeddings-1))
        out = self.transformer(emb)                  # (B, T, embed_dim)

        # CLS embedding: mean pooling trên non-padding tokens
        pad_mask = (x != 0).float().unsqueeze(-1)
        z = (out * pad_mask).sum(1) / pad_mask.sum(1)
        z = self.to_latent(z)                        # (B, latent_dim)

        logits = self.classifier(out)                # (B, T, vocab)
        return z, logits, mask_positions
```

---

## So sánh ba phương án

| | A: n-gram TF-IDF | B: Seq Autoencoder | C: Masked Transformer |
|---|---|---|---|
| **Khó triển khai** | Dễ (2–3 ngày) | Trung bình (1–2 tuần) | Khó (2–3 tuần) |
| **Novelty** | Thấp–Trung | Trung | Cao |
| **Có thể giải thích** | Dễ | Trung | Khó |
| **Rủi ro không hội tụ** | Thấp | Trung | Cao |
| **Phần cứng cần** | CPU | CPU (đủ) | CPU (đủ, hơi chậm) |
| **Baseline để so sánh** | Trực tiếp vs V7 | Trực tiếp vs V7+AE | Trực tiếp vs V7 |

---

## Kế hoạch đề xuất: A → B theo trình tự

### Tuần 1: Phương án A (n-gram)
- [ ] Trích graphlet sequences theo thứ tự từ code Duckworth hiện có
- [ ] Tạo bigram + trigram vocabulary, lọc df ≥ 6
- [ ] Fit TF-IDF + Spectral clustering (copy V7, chỉ đổi features)
- [ ] So sánh V-measure: n-gram vs unigram (V7) vs LDA

### Tuần 2–3: Phương án B (Seq AE)
- [ ] Chuẩn bị sequences dạng tensor (graphword ID sequences)
- [ ] Train GRU AE trên 5 seed, 100 epoch
- [ ] Đánh giá: clustering (V-measure), linear probe, leave-one-day-out
- [ ] So sánh trực tiếp vs AE histogram (kết quả cũ đã có)

### Tuần 4: Tổng hợp và viết
- [ ] Bảng so sánh đầy đủ: LDA → V7 → n-gram → Seq AE
- [ ] Phân tích khi nào thứ tự quan trọng vs không quan trọng
- [ ] Tuyên bố tính mới rõ ràng: "thay bag-of-words bằng sequence model trong pipeline QSR"

---

## Tuyên bố tính mới có thể bảo vệ được

> "Duckworth 2017 biểu diễn hoạt động bằng **bag-of-graphlets** — mất thứ tự thời gian.
> Đề tài này thay thế bước đó bằng **mô hình chuỗi trên graphlet** (n-gram/GRU),
> giữ nguyên toàn bộ pipeline QSR và đánh giá trên cùng Leeds Kitchen dataset.
> Thực nghiệm cho thấy [kết quả sau khi chạy]."

Đây là đóng góp ở mức "incremental improvement with justification" — **phù hợp với khóa luận tốt nghiệp đại học/thạc sĩ**.

---

*Ngày: 13/10/2026 | Cần phê duyệt trước khi triển khai*
