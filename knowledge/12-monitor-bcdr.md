# Giám sát, sao lưu và khôi phục thảm họa
<!-- refs: insights diag loganalytics alerts advisor backup asr bcdr updmgr -->

## 1. Giám sát

![Mọi dữ liệu giám sát AVD đều về Log Analytics workspace.](diagrams/monitor-flow.svg)

| Công cụ | Dùng cho |
|---|---|
| **AVD Insights** | Workbook trên **Log Analytics workspace**. Session host gửi dữ liệu qua **Azure Monitor Agent** (Q204, Q242) |
| Diagnostic settings (host pool, workspace, app group) | Gửi log về Log Analytics. Bảng **WVDConnections** chứa ClientOS, ClientVersion, CorrelationId (Q241, Q244) |
| Activity log | Thao tác control plane trên tài nguyên Azure. **Không** có thông tin client |
| Azure Advisor | Khuyến nghị, ví dụ "No validation environment enabled" (Q205) |
| Update Management (cũ) | Cần Log Analytics + Automation account. Hiện nay dùng **Azure Update Manager** (Q216) |

**KQL đếm số lần kết nối mỗi ngày:**

```kusto
WVDConnections
| where UserName == "user1@contoso.com"
| summarize dcount(CorrelationId) by bin(TimeGenerated, 1d)
```

## 2. Azure Backup: chọn vault

| Tài nguyên | **Recovery Services vault** | **Backup vault** |
|---|---|---|
| Azure VM (session host) | ✔ (VM Trusted launch cần **Enhanced policy**) | ✘ |
| Azure Files (profile) | ✔ (snapshot, tối đa 6 lần/ngày, mỗi 4 giờ) | ✘ |
| Managed disk (data disk) | ✘ | ✔ (Azure Disk Backup) |
| Blob | ✘ | ✔ |
| Image trong gallery | ✘ | ✘ |

**Quy tắc:**
- Vault phải **cùng region** với tài nguyên (Q222, Q229).
- Một storage account chỉ đăng ký với **một** Recovery Services vault. Muốn đổi vault: Stop backup → Unregister → cấu hình trên vault mới (Q120).
- Disk Backup: tạo Backup vault, policy/backup, cấp quyền cho managed identity của vault (Q218).
- Liên quan: Q194, Q209, Q235, Q240, Q243, Q258.

## 3. Disaster recovery cho AVD

![Active-passive: region DR có sẵn host pool, profile và image. Chuyển đổi thủ công khi cần.](diagrams/dr-active-passive.svg)

| Mô hình | Đặc điểm | Chọn khi |
|---|---|---|
| **Active-passive** | Host pool dự phòng ở region 2 tạo sẵn hoặc bật khi cần. Failover **thủ công**, nhanh | "manual failover", "test mỗi 6 tháng", "minimize cost" (Q203, Q274) |
| **Active-active** | Cả hai region cùng chạy | Không chấp nhận gián đoạn, chi phí cao |
| **Azure Site Recovery** | Replicate VM sang region khác (cần **Recovery Services vault** trước) | Personal host pool, VM có dữ liệu riêng (Q198, Q215) |

**Quy tắc:**
- Một host pool **không** được chứa session host ở nhiều region. Mỗi region một host pool (Q312).
- Profile: **FSLogix Cloud Cache** ở 2 region, hoặc sao chép profile. Không dựa vào GRS nếu cần đồng bộ (Q227).
- Image: replicate gallery sang region DR.
- Danh tính và mạng: DC/DNS và kết nối on-prem ở region DR.

## 4. Đánh giá trước khi chuyển từ RDS

**Azure Migrate + Lakeside SysTrack**: tạo project, đăng ký Lakeside, cài agent lên máy RDS để thu dữ liệu sử dụng và nhận khuyến nghị cấu hình (Q245).

## 5. Chuyển User Profile Disk sang FSLogix

Dùng script FSLogix migration, cần các module **Hyper-V, ActiveDirectory, Pester** (Q339).
