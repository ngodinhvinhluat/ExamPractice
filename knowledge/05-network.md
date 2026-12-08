# Mạng cho Azure Virtual Desktop
<!-- refs: netconn fqdn bandwidth latency shortpath fwavd nsg servicetags udr peering dnsvnet privatelink filespe proxy -->

## 1. Luồng kết nối (reverse connect)

![Cả client và session host đều gọi ra ngoài, không ai gọi vào host. Shortpath chỉ thay đường dữ liệu RDP sang UDP.](diagrams/reverse-connect.svg)

- Session host **không cần cổng inbound** hay public IP. Agent chủ động kết nối ra ngoài.
- Lưu lượng client tới AVD đi **qua Internet tới IP public của Microsoft**, không đi qua VPN S2S. Vì vậy QoS phải ưu tiên rule HTTPS tới Azure/M365 (Q7).
- Vì lý do đó, **NSG/Firewall trong VNet không lọc được người dùng theo vị trí**. Muốn giới hạn vị trí thì dùng **Conditional Access + named locations** (Q108, Q142).

<!-- quiz -->
? Session host AVD cần mở cổng inbound nào từ Internet?
+ Không cần cổng inbound nào
- TCP 3389
- TCP 443
= Reverse connect: agent trên host chủ động kết nối ra ngoài.
? Chỉ cho phép kết nối AVD từ văn phòng. Dùng gì?
- NSG trên subnet session host
+ Conditional Access với named locations
- Azure Firewall
= Người dùng kết nối tới IP public của Microsoft, không đi vào VNet, nên NSG/Firewall không lọc được theo vị trí (Q108).
<!-- /quiz -->

## 2. Lọc lưu lượng ra (outbound)

| Cách | Dùng khi |
|---|---|
| **NSG** + service tag (WindowsVirtualDesktop, AzureCloud, AzureMonitor…) | Cho phép endpoint bắt buộc rồi Deny Internet (Q35) |
| **Azure Firewall** + FQDN tag *WindowsVirtualDesktop*, *Office365* | Lọc theo FQDN, quản lý tập trung bằng Firewall Manager. Cần **DNS Proxy** cho network rule dùng FQDN. |
| **UDR 0.0.0.0/0 → firewall** | Ép mọi lưu lượng ra qua firewall (hub-spoke) |

![Mô hình hub-spoke: UDR ép lưu lượng ra Internet qua firewall, còn lưu lượng tới Azure Files đi private endpoint.](diagrams/outbound.svg)

Không lọc được bằng: RDP Properties, address space, IP configuration của NIC (Q26, Q36, Q37).

Endpoint đáng nhớ: **`azkms.core.windows.net:1688`** (kích hoạt Windows) (Q207).

<!-- quiz -->
? Azure Firewall có network rule dùng FQDN thì cần bật gì?
+ DNS Proxy
- Threat intelligence
- Forced tunneling
= Network rule dùng FQDN cần firewall làm DNS Proxy để phân giải tên.
<!-- /quiz -->

## 3. DNS và kết nối nội bộ

- Session host **join domain** phải dùng DNS của AD. Đặt **DNS servers ở cấp VNet** trỏ về DC. Nên khai báo 2 DC để dự phòng, DC trong Azure để đầu tiên (Q14, Q277, Q327).
- Với Entra Domain Services: sau khi tạo managed domain, cập nhật DNS của VNet về 2 IP của managed domain (Q2).
- Kết nối on-prem: **VPN gateway** (trong subnet **GatewaySubnet**) + **local network gateway** + connection **Site-to-site (IPsec)** (Q259). Thêm dải on-prem mới thì sửa **address space của local network gateway** (Q60).
- Subnet chiếm hết address space thì phải **thêm address space cho VNet** trước rồi mới tạo GatewaySubnet (Q52).

<!-- quiz -->
? Session host không join được domain vì không phân giải được tên domain. Sửa ở đâu?
+ DNS servers ở cấp VNet trỏ về DC
- DNS của NIC trỏ về 8.8.8.8
- Thêm private DNS zone `privatelink.file.core.windows.net`
= Host join domain phải dùng DNS của AD (Q14).
<!-- /quiz -->

## 4. Peering, private endpoint, service endpoint

| Nhu cầu | Giải pháp |
|---|---|
| VM ↔ VM ở VNet/region khác qua backbone | **VNet peering** (global peering khác region) (Q214) |
| Session host → Storage/Azure Files qua IP private, khác region được | **Private endpoint** (+ private DNS zone `privatelink.file.core.windows.net`) |
| Session host → Storage cùng region, đi đường backbone tối ưu | **Service endpoint** Microsoft.Storage (Q319) |
| Bắc cầu VNet1 → VNet2 → VNet3 | Peering **không bắc cầu**. Cần NVA/gateway + UDR (Q262) |

<!-- quiz -->
? VNet1 peering VNet2, VNet2 peering VNet3. VM trong VNet1 có tới VNet3 được không?
- Được, peering tự bắc cầu
+ Không, cần peering trực tiếp hoặc NVA/gateway kèm UDR
- Được, nếu cả ba VNet cùng region
= Peering không bắc cầu (Q262).
<!-- /quiz -->

## 5. Private Link cho AVD

| Sub-resource | Gắn với | Dùng cho |
|---|---|---|
| **connection** | **Host pool** | Lưu lượng RDP/agent |
| **feed** | **Workspace** | Tải danh sách tài nguyên |
| **global** | Một workspace (nên dùng workspace placeholder riêng) | Khám phá feed lần đầu, mỗi deployment một cái |

Trước tiên phải **re-register resource provider Microsoft.DesktopVirtualization** (Q263, Q267). Số endpoint tối thiểu: mỗi host pool một endpoint *connection* (Q316).

<!-- quiz -->
? Private Link cho AVD: sub-resource *connection* gắn vào đâu?
+ Host pool
- Workspace
- Storage account
= *connection* gắn vào host pool, *feed* gắn vào workspace, *global* gắn vào một workspace placeholder.
? Trước khi dùng Private Link cho AVD phải làm gì?
+ Re-register resource provider Microsoft.DesktopVirtualization
- Tạo Azure Firewall
- Tắt RDP Shortpath
= Đây là bước đầu tiên (Q263, Q267).
<!-- /quiz -->

## 6. RDP Shortpath và QoS

- **RDP Shortpath**: chuyển lưu lượng RDP sang **UDP trực tiếp**.
  - *Managed networks*: client có đường riêng tới host (VPN/ExpressRoute), host lắng nghe UDP 3390.
  - *Public networks*: dùng STUN/TURN.
  - **Web client không hỗ trợ** Shortpath (Q213).
- Firewall trên host cho Shortpath: chương trình **svchost.exe** (dịch vụ TermService) (Q155).
- **QoS** cần **RDP Shortpath trước** (Q232, Q256). Dùng DSCP **46 (EF)** gắn cho **svchost.exe** (Q239).

<!-- quiz -->
? Người dùng dùng web client. RDP Shortpath có hoạt động không?
- Có, với public networks
+ Không, web client không hỗ trợ Shortpath
- Có, nếu bật QoS
= Web client không hỗ trợ RDP Shortpath (Q213).
? Muốn bật QoS cho lưu lượng RDP. Điều kiện cần có trước?
+ RDP Shortpath
- Private Link
- Azure Bastion
= QoS (DSCP 46) áp dụng cho lưu lượng UDP của Shortpath (Q232, Q256).
<!-- /quiz -->

## 7. Băng thông và độ trễ

| Workload (tham khảo cho đề) | Băng thông mỗi phiên |
|---|---|
| Light | 1,5 Mbps |
| Medium | 3 Mbps |
| Heavy | 5 Mbps |
| Power | 15 Mbps |

Chỉ tính người dùng **đi qua đường truyền đang xét**. Người làm ở nhà không qua VPN thì không tính vào băng thông văn phòng (Q13: 10 × 1,5 + 5 × 3 + 5 × 5 = 55 Mbps).

Chọn region có độ trễ thấp: **Azure Virtual Desktop Experience Estimator** (công cụ cũ, có trong đề) (Q9). Sau khi triển khai thì xem *Connection quality* trong Insights.

<!-- quiz -->
? Văn phòng có 20 người Light và 10 người Medium đi qua VPN, 5 người Heavy làm ở nhà. Đường VPN cần bao nhiêu băng thông?
- 85 Mbps
+ 60 Mbps
- 45 Mbps
= 20 × 1,5 + 10 × 3 = 60 Mbps. Người làm ở nhà không đi qua VPN nên không tính.
<!-- /quiz -->

## 8. Quản trị viên truy cập VM

- **Azure Bastion**: RDP ngay trên portal, VM không cần public IP (Q105, Q130). Một Bastion phục vụ được các VNet đã peering (Q282).
- Dùng **mstsc/Azure CLI** (`az network bastion rdp`) cần **Standard SKU + Native client support** (Q82, Q169).
- **JIT VM access**: thuộc **Defender for Servers Plan 2**, cần **NSG** (trên NIC hoặc subnet) (Q80, Q89).

<!-- quiz -->
? Admin muốn RDP vào session host bằng mstsc qua Azure Bastion. Cần gì?
- Bastion Basic SKU
+ Bastion Standard SKU bật Native client support
- Public IP cho session host
= Native client (mstsc, `az network bastion rdp`) cần Standard SKU (Q82, Q169).
<!-- /quiz -->
