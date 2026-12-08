# Scaling plan, Start VM on Connect, tiết kiệm compute
<!-- refs: scaling startvm automation autoscaletrouble -->

## 1. Scaling plan (autoscale)

Một scaling plan gồm **các lịch (schedule)**. Mỗi lịch có 4 giai đoạn: **Ramp-up → Peak → Ramp-down → Off-peak**.

![Pool 20 host trong một ngày. Số host chạy bám theo số phiên, nên ngoài giờ gần như không tốn tiền compute.](diagrams/scaling-day.svg)

| Thiết lập | Ý nghĩa |
|---|---|
| **Minimum percentage of hosts** (ramp-up) | Số host bật sẵn khi vào giai đoạn. Ví dụ 20% × 20 host = **4 host** (Q54). |
| **Capacity threshold** | Tỉ lệ dùng (phiên ÷ sức chứa của các host đang chạy). Vượt ngưỡng thì bật thêm host. |
| **Load balancing** theo giai đoạn | Thường breadth-first lúc ramp-up/peak, depth-first lúc ramp-down |
| Ramp-down: *force logoff*, *wait time*, *notification* | Cách đăng xuất người dùng trước khi tắt host |

**Điều kiện gán (Q237):** scaling plan phải **cùng region** và **cùng loại pool** (Pooled hoặc Personal) với host pool.

**Quyền:** gán role **Desktop Virtualization Power On Off Contributor** cho **service principal "Azure Virtual Desktop"** (ở subscription hoặc resource group chứa VM). Người gán scaling plan cho host pool cần quyền ghi trên cả host pool và scaling plan, ví dụ Owner hoặc Desktop Virtualization Contributor (Q293–Q297).

**Thử tay:** đổi giờ bắt đầu, % tối thiểu và capacity threshold để xem số host chạy theo từng giờ. Bấm vào một cột để xem cách tính.

<!-- widget: scaleplan -->

<!-- quiz -->
? Pool 30 host, ramp-up minimum percentage of hosts 20%. Đầu giai đoạn ramp-up có bao nhiêu host chạy sẵn?
- 2
+ 6
- 20
= 20% × 30 = 6 host.
? Max session limit 10, capacity threshold 50%, đang có 120 phiên. Theo công thức autoscale cần bao nhiêu host?
- 12
+ 24
- 60
= Host cần = phiên ÷ (max × threshold) = 120 ÷ (10 × 50%) = 24.
? Không gán được scaling plan cho host pool. Nguyên nhân có thể là gì?
+ Scaling plan ở region khác host pool
- Host pool dùng depth-first
- Scaling plan có hai schedule
= Scaling plan phải cùng region và cùng loại pool với host pool (Q237).
? Service principal Azure Virtual Desktop cần role nào để scaling plan chạy?
- Desktop Virtualization Power On Contributor
+ Desktop Virtualization Power On Off Contributor
- Virtual Machine Contributor
= Scaling plan vừa bật vừa tắt VM, nên cần Power On Off Contributor.
<!-- /quiz -->

## 2. Start VM on Connect

- Bật trong **Properties của host pool** (Q57, Q299).
- Khi người dùng kết nối mà **không còn host đang chạy có chỗ trống**, AVD tự bật một VM đang deallocated.
- **Role:** **Desktop Virtualization Power On Contributor** cho service principal **Azure Virtual Desktop** (Q79, Q231). Managed identity của VM không dùng được, vì VM đang tắt.

![Start VM on Connect chỉ bật VM đang tắt khi mọi host đang chạy đã hết chỗ.](diagrams/startvm.svg)

**Tính nhanh (Q279):** max 5 phiên, Host1 có 3 phiên, Host2 có 2 phiên, Host3 đang tắt. Còn trống 2 + 3 = 5 chỗ, nên người thứ **6** mới làm Host3 khởi động.

<!-- quiz -->
? Max 4 phiên. Host1 có 4 phiên, Host2 có 2, Host3 đang tắt. Người thứ mấy kế tiếp làm Host3 bật?
- Người thứ 7
- Người thứ 8
+ Người thứ 9
= Đang có 6 phiên. Host2 còn 2 chỗ cho người thứ 7 và 8. Người thứ 9 không còn chỗ, nên Start VM on Connect bật Host3.
? Start VM on Connect bật ở đâu?
+ Properties của host pool
- Trong scaling plan
- Trên từng session host
= Start VM on Connect là thuộc tính của host pool (Q57, Q299).
<!-- /quiz -->

## 3. Cách cũ: Azure Automation

| Công cụ | Ghi chú |
|---|---|
| Scaling tool (Automation runbook + Logic App) | Có trong đề cũ (Q190). Hiện nay thay bằng scaling plan. |
| Xác thực runbook | Dùng **managed identity** của Automation account (Run As account đã bị ngừng) (Q192) |
| Start/Stop VMs during off-hours (v1) | Biến `External_ExcludeVMNames` loại trừ VM không được tắt (Q197) |
| "VM chỉ chạy trong giờ làm việc" (case Contoso) | Đáp án đề: Azure Automation. Thực tế hiện nay: scaling plan (Q226, Q342) |

<!-- quiz -->
? Runbook Azure Automation cần xác thực để tắt VM. Dùng gì?
- Run As account
+ Managed identity của Automation account
- Tài khoản admin lưu trong biến
= Run As account đã bị ngừng (Q192).
<!-- /quiz -->

## 4. Mẹo thi

- "Bật host khi nhu cầu tăng" → **scaling plan**.
- "Người dùng kết nối vào host đang tắt" → **Start VM on Connect**.
- "Phân bổ tài nguyên theo số phiên" → **scaling plan**, không phải VMSS hay load balancer (Q223).
- Scaling plan nằm ở region khác hoặc khác loại pool → không gán được.
