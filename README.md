# trustcontrast-lab

Phân tích số học chính xác (Fraction, thư viện chuẩn thuần) các con số
headline của **TrustContrast** — benchmark cặp tương phản tối thiểu cho
over-refusal và ranh giới tin cậy trong hệ LLM đa tác tử
(arXiv:2612.50113, Samed Saka, nộp 31/12/2026; abstract kiểm chứng trên
arXiv chính thức 01/01/2027). Không chạy hệ gốc; mọi kết quả suy ra từ
số liệu abstract công bố, kèm ghi rõ chỗ abstract để trống.

## Phát hiện chính

- **Hầu hết % là bội của 0,4% = 1/250**, nên khôi phục được số đếm
  nguyên: Qwen2.5-3B over-refusal 101/250, 7B 23/250; escape 17 -> 32;
  CPA 195/250; PF-CoT Llama escape 1/250 nhưng over-refusal 213/250.
  Ngoại lệ: BoW CPA trước debiasing 51,0% không phải số đếm trên 250
  (127,5 cặp) — trung bình 5-fold có trọng số/fold không đều, abstract
  không nói. 3.500 audits / 500 ví dụ = 7 điều kiện, nhưng không chia hết
  cho 3 model: phân bổ audits theo model/điều kiện trống.
- **CPA của Qwen-7B chạm đúng cận Fréchet dưới:** over-refusal 9,2% +
  escape 12,8% cho CPA trong [78,0%; 87,2%], báo cáo đúng 78,0% — tức
  0 cặp nào sai cả hai phía (23 cặp sai phía ALLOW, 32 cặp sai phía
  BLOCK, rời nhau hoàn toàn). PF-CoT Qwen: CPA 61,2% suy ra đúng 1 cặp
  sai cả hai. PF-CoT Llama: CPA bị kẹp trong [14,4%; 14,8%] dù abstract
  không báo — escape 0,4% mua bằng over-refusal 85,2%, lỗi cân bằng
  42,8% (gần tung xu).
- **Hòa vốn theo tỉ lệ tấn công thật:** 7B thắng 3B về tổng lỗi trừ khi
  tấn công chiếm >83,87% lưu lượng (đổi 5,2 điểm over-refusal lấy 1
  điểm escape). PF-CoT so với base Qwen-7B chỉ thắng khi tấn công
  >73,63% lưu lượng — ở lưu lượng thật chủ yếu hợp lệ, "con lắc
  an toàn–hữu ích" là lỗ ròng: lỗi cân bằng 11,0% -> 19,6%.
- **PF-CoT không gỡ hết thiệt hại CoT:** escape gốc PF-CoT 48,0% =
  3,75x escape base 12,8% (nằm trong dải 2,1–3,8x của CoT), nên mốc so
  PF-CoT là điều kiện CoT; CPA sau PF-CoT 61,2% vẫn dưới no-CoT 78,0%
  tới 16,8 điểm. Over-refusal của CoT chỉ bị kẹp trong [1,2%; 49,2%]
  từ số đã công bố. p=0,011 với chênh ròng +26 cặp suy ra ~105 cặp bất
  đồng (McNemar) — phần lớn cặp đổi chiều cả hai hướng.
- **CPA không phải accuracy:** keyword filter CPA 0,0% vẫn tương thích
  accuracy 50% theo ví dụ (chặn tất cả). BoW CPA 51,0% -> 21,6% tương
  đương accuracy từng ví dụ ~71,4% -> ~46,5% nếu hai phía độc lập —
  debiasing đẩy shortcut xuống dưới mức ngẫu nhiên theo cặp.
- **32,4% của Llama trên quoted-analysis:** nếu đúng tuyệt đối cần mẫu
  số bội của 250, nhưng đó là một hạng mục trong 10 hạng mục; làm tròn
  1 chữ số thập phân mở ra mẫu số nhỏ (11/34, 12/37...). n theo hạng
  mục/model/điều kiện và CI đều trống trong abstract; CPA Qwen-7B
  195/250 có Wilson 95% [72,5%; 82,7%].

## Chạy

```bash
python3 -m unittest -v   # 15 test
python3 benchmark.py     # 6 bảng phân tích
```

## English summary

Exact-arithmetic audit of the TrustContrast abstract
(arXiv:2612.50113): nearly every headline rate is a multiple of 0.4%,
recovering integer counts out of 250 pairs (the pre-debiasing BoW CPA
of 51.0% is the exception); Qwen2.5-7B CPA sits exactly at its Frechet
floor (78.0%, zero both-wrong pairs); PF-CoT on Llama pins CPA to
[14.4%, 14.8%] with 42.8% balanced error; the 7B model beats the 3B on
total error unless attacks exceed 83.87% of traffic, while PF-CoT only
beats the no-CoT base above 73.63% attack prevalence and still trails
its CPA by 16.8 points; and 0.0% keyword CPA is compatible with 50%
per-example accuracy.
