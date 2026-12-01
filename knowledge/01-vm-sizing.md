# Chọn dòng VM theo workload và chi phí
<!-- refs: vmsizes sizes gpu quota spot reserved ephemeral disks avset -->

Chọn VM có trong mọi domain của đề. Nên làm theo thứ tự: **workload → dòng VM → số vCPU/RAM → loại đĩa → cách trả tiền**.

## 1. Đọc tên size của Azure

Ví dụ `Standard_D4s_v5`, `Standard_NV12ads_A10_v5`:

| Phần | Ý nghĩa | Ví dụ |
|---|---|---|
| Chữ cái đầu (family) | Loại workload | D = đa dụng, E = nhiều RAM, F = nhiều CPU, N = GPU, B = burstable |
| Số | Số vCPU | D**4** = 4 vCPU |
| `s` | Hỗ trợ **Premium SSD** | D4**s** |
| `a` / `d` | CPU AMD / có đĩa tạm cục bộ | D4**a**s, D4**d**s |
| `_v5` | Thế hệ phần cứng (mới hơn thường rẻ hơn trên mỗi hiệu năng) | v3, v4, v5 |

**Mẹo thi:** đề hay ghi "must support premium storage". Khi đó chỉ chọn size có chữ **s** (Dsv4, Esv5, NVv3…).

## 2. Bảng chọn dòng VM

![Đi từ workload tới dòng VM. Chữ **s** trong tên size (Dsv5, Esv5) là hỗ trợ Premium SSD.](diagrams/vm-series.svg)

| Dòng | Đặc điểm | Dùng cho AVD khi | Ví dụ trong đề |
|---|---|---|---|
| **D** (Dsv4, Dsv5, Dasv5) | Cân bằng CPU/RAM | Văn phòng, Office 365, Teams, đa số pool multi-session | Q5 Pool2 (Office + Teams) → Dsv4 |
| **E** (Esv5) | Nhiều RAM trên mỗi vCPU | Ứng dụng ngốn RAM, nhiều tab, phân tích dữ liệu | Q23 "memory optimized" → E |
| **F** (Fsv2) | Nhiều CPU trên mỗi RAM | Tính toán, build, app nặng CPU | Q23 "high CPU-to-memory" → F |
| **N**: NV, NVadsA10 v5 | **GPU cho đồ họa/VDI** | CAD, render, dựng video, tăng tốc đồ họa | Q5 Pool1 → NVv3 |
| **N**: NC / ND | GPU cho tính toán/AI | Không phải lựa chọn VDI thông thường | |
| **B** (Bs, Bsv2) | **Burstable**: tích CPU credit khi rảnh, dùng khi tải cao | Dev/test, pool ít người, tải thất thường | Q43 "accumulate credits" → B |
| **A** | Cấp thấp, không có credit | Lab, không khuyến nghị cho người dùng thật | |
| **H** | HPC | Không dùng cho VDI | |

> Câu hỏi về **GPU**: phân biệt **NV** (Visualization, dành cho VDI và đồ họa) và **NC/ND** (Compute, AI). Đề VDI gần như luôn chọn NV.

## 3. Ước lượng số host và số vCPU (multi-session)

Microsoft đưa ra mật độ người dùng tham khảo cho mỗi vCPU (trang *Session host virtual machine sizing guidelines*):

| Workload | Người dùng / vCPU | VM ví dụ | Đĩa OS tối thiểu |
|---|---|---|---|
| Light | 6 | D2s_v5, D4s_v5 | 32 GB |
| Medium | 4 | D4s_v5, D8s_v5 | 32 GB |
| Heavy | 2 | D8s_v5, D16s_v5 | 32 GB |
| Power | 1 | D16s_v5 (+ GPU) | 64 GB |

Một số quy tắc đi kèm:
- Mỗi session host multi-session nên có **từ 4 vCPU trở lên**, không nên dùng 2 vCPU cho môi trường thật. Từ 16 vCPU trở lên lợi ích giảm dần, thường tốt hơn là nhiều VM 8–16 vCPU.
- RAM tham khảo: khoảng 2–4 GB mỗi người với Light/Medium, nhiều hơn với Heavy.

**Công thức:**
- Số host = (số người dùng đồng thời) ÷ (số người mỗi host).
- vCPU mỗi host = (người mỗi host) ÷ (người/vCPU theo workload).

**Ví dụ (Q55):** 400 người mỗi ca, mỗi host 16 người, workload Medium.
- Số host = 400 ÷ 16 = **25 host**.
- vCPU mỗi host = 16 ÷ 4 = **4 vCPU**.
- Ca khác giờ không cộng dồn, nên tính theo số người **đồng thời** chứ không theo tổng người dùng.

**Ví dụ chịu lỗi (Q221):** cần 60 phiên với 4 host và vẫn phục vụ đủ khi 1 host hỏng. Còn 3 host chạy, nên max session limit = 60 ÷ 3 = **20**.

**Thử tính:** đổi số người dùng, workload và cỡ VM để xem số host, max session limit, tổng vCPU cần quota và chi phí khi chạy 24/7 so với chỉ chạy giờ làm việc.

<!-- widget: vmcalc -->

## 4. Đĩa và tùy chọn tạo VM

| Tùy chọn | Ghi chú cho đề thi |
|---|---|
| **Premium SSD** | Cần size có `s`. Khuyến nghị cho đĩa OS của session host. |
| **Standard SSD/HDD** | Rẻ hơn, dùng cho lab/test. |
| **Ephemeral OS disk** | Đĩa OS nằm trên cache/đĩa tạm của host, **miễn phí, khởi động nhanh, reimage nhanh**. Dữ liệu mất khi reimage/deallocate. Hợp với **pooled + FSLogix**. Không hợp với personal. |
| **Đĩa tạm (D:)** | Chứa pagefile. Muốn trả chữ D cho đĩa dữ liệu thì chuyển pagefile sang C, đổi chữ ổ đĩa tạm, thêm đĩa mới làm D, rồi chuyển pagefile về lại (Q30). |
| **Gen1 / Gen2** | **Trusted launch** (Secure Boot, vTPM) cần **Gen2**. Windows 11 cần vTPM nên dùng Gen2. |
| **Băng thông mạng** | Giới hạn **theo size VM**. Thêm NIC không tăng băng thông (Q133, Q238). |

## 5. Tối ưu chi phí

| Cách | Tiết kiệm | Khi nào dùng |
|---|---|---|
| **Pooled + multi-session** | Nhiều người dùng chung một VM | Hầu hết người dùng văn phòng |
| **Scaling plan / Start VM on Connect** | Chỉ trả tiền compute khi VM chạy (deallocated thì không tính compute) | Pool có giờ làm việc rõ ràng |
| **Reserved Instances** (1 hoặc 3 năm) | Tới khoảng 70% so với pay-as-you-go | Số host chạy ổn định, chạy cả ngày |
| **Azure Savings Plan for compute** | Cam kết số tiền/giờ, linh hoạt dòng VM | Tải thay đổi dòng/region |
| **Spot VM** | Rẻ nhưng **có thể bị thu hồi** | Không dùng cho người dùng thật, chỉ cho dev/test |
| **B-series** | Rẻ cho tải thấp, thất thường | Pool nhỏ, dev/test |
| **Azure Hybrid Benefit / quyền Windows client** | Không trả phí license Windows trong giá VM | Luôn áp dụng (LicenseType = `Windows_Client`), xem chủ đề License |
| **Ephemeral OS disk** | Không trả phí đĩa OS | Pool pooled không lưu dữ liệu trên host |

## 6. Quota

Mỗi subscription có **quota vCPU theo region và theo family**. Ví dụ đang dùng 40/50 vCPU mà cần thêm 10 VM D8s_v3 thì phải **gửi yêu cầu tăng quota** (Service and subscription limits), như Q16. Tắt bớt VM hay đổi size chỉ là chữa cháy.

## Câu thường gặp

- **"Minimize costs" + Office/Teams** → D-series có `s`, pooled multi-session.
- **"Graphics/CAD/video" + pooled** → NV-series.
- **"Credits"/"burst"** → B-series.
- **"Mỗi host chịu được X phiên khi một host hỏng"** → chia tổng phiên cho (số host − 1).
- **Băng thông VM không đủ** → tăng size VM.
- **Không triển khai được do vượt vCPU** → tăng quota.
