# Bảo mật và trải nghiệm phiên
<!-- refs: rdp security screencap watermark defender wdac applocker intune intunecfg policy locks remotefx -->

## 1. RDP Properties (cấu hình trên host pool)

![RDP Properties chỉ điều khiển kết nối. Thứ gì chạy trong Windows thì cấu hình trên session host.](diagrams/where-settings.svg)

| Nhóm | Ví dụ | Câu |
|---|---|---|
| Device redirection | Clipboard `redirectclipboard:i:0`, ổ đĩa `drivestoredirect:s:`, audio `audiomode:i:2` (tắt âm thanh) | Q122, Q217, Q338 |
| Display | Scale factor `desktopscalefactor:i:125`, độ phân giải `desktopwidth/desktopheight`, đa màn hình | Q57, Q185 |
| Advanced/Custom | `targetisaadjoined:i:1`, `enablerdsaadauth:i:1` | Q261 |

**RDP Properties không làm được:** idle timeout, giới hạn thời lượng phiên, lọc Internet, chặn chạy ứng dụng (Q70, Q75).

## 2. Giới hạn thời gian phiên bằng GPO

Đường dẫn: *Administrative Templates → Windows Components → Remote Desktop Services → Remote Desktop Session Host → **Session Time Limits***.

- *Set time limit for disconnected sessions* = **Immediately**: đăng xuất ngay khi ngắt kết nối (Q93). Nhánh Security, Remote Session Environment và Connections không làm được việc này (Q91, Q92, Q94).
- Idle timeout, active session limit: cài đặt có ở **cả Computer và User Configuration**. Khi trùng thì **Computer thắng** (Q106).
- Host join Entra DS: sửa GPO **AADDC Computers / AADDC Users** (Q68, Q69). Host join AD on-prem: GPO trong domain. Với user settings thì cần **loopback processing** khi GPO link vào OU chứa máy (Q127).

## 3. Chống rò rỉ dữ liệu

| Tính năng | Cách bật |
|---|---|
| **Screen capture protection** | Chính sách AVD (ADMX/Intune) trên session host (Q86, Q104) |
| **Watermarking** (mã QR) | Chính sách AVD trên host. Client không hỗ trợ (mstsc) không được watermark (Q99, Q112) |
| Chặn clipboard/drive | RDP Properties hoặc Intune configuration profile (Q102, Q217) |

## 4. Kiểm soát ứng dụng và cấu hình máy

- Chặn chạy file .exe ngoài app được publish: **AppLocker** hoặc **WDAC** (Q71).
- WDAC: chuyển XML sang **binary** (`ConvertFrom-CIPolicy`), copy vào `C:\Windows\System32\CodeIntegrity\CiPolicies\Active` (Q87).
- Cấu hình Edge trên máy hybrid join đã enroll Intune: **Intune configuration profile**, hoặc **GPO on-prem** (Q138, Q139). Compliance policy chỉ đánh giá, không cấu hình (Q140). GPO trong Entra DS không áp dụng cho máy join AD on-prem (Q147).
- Intune quản lý cập nhật: máy AD-joined phải **hybrid Entra joined** để auto-enroll (Q151, Q208).
- Chỉ cho phép VM extension đã duyệt: **Azure Policy** (Q225).
- Thêm user vào nhóm Administrators cục bộ (personal pool): **GPO Preferences – Local Users and Groups** (Q76).

## 5. Defender và bảo vệ VM

| Nhu cầu | Giải pháp |
|---|---|
| Antimalware cho VM | **Microsoft Antimalware extension** (Q65) |
| Defender for Endpoint cho VDI | Script onboarding VDI **chạy lần khởi động đầu** (startup script/GPO), **không** chạy trước Sysprep (Q98, Q116) |
| License | M365 E5 bao gồm MDE cho **client OS**. Windows Server cần **Defender for Servers** (Q307) |
| JIT VM access | **Defender for Servers Plan 2**, cần NSG. Yêu cầu từ trang Connect, Defender for Cloud, hoặc Configuration của VM (Q85, Q89) |
| Trạng thái Defender AV | `Get-MpComputerStatus` (Q270) |
| Secure Boot + vTPM | **Trusted launch** (Gen2) (Q220) |
| Windows Security | Controlled folder access nằm ở **Virus & threat protection**. Reputation-based protection nằm ở **App & browser control** (Q119) |

## 6. Hiệu năng hiển thị

Performance Monitor → **RemoteFX Graphics(*)\Frames Skipped/Second** (Insufficient Server/Network/Client Resources) cho biết thiếu tài nguyên ở đâu (Q38, Q233). Lấy session ID bằng `qwinsta` (Q193).
