# Mạng cho Azure Virtual Desktop
<!-- refs: netconn fqdn bandwidth latency shortpath fwavd nsg servicetags udr peering dnsvnet privatelink filespe proxy -->

## 1. Luồng kết nối (reverse connect)

![Cả client và session host đều gọi ra ngoài, không ai gọi vào host. Shortpath chỉ thay đường dữ liệu RDP sang UDP.](diagrams/reverse-connect.svg)

- Session host **không cần cổng inbound** hay public IP. Agent chủ động kết nối ra ngoài.
- Lưu lượng client tới AVD đi **qua Internet tới IP public của Microsoft**, không đi qua VPN S2S. Vì vậy QoS phải ưu tiên rule HTTPS tới Azure/M365 (Q7).
- Vì lý do đó, **NSG/Firewall trong VNet không lọc được người dùng theo vị trí**. Muốn giới hạn vị trí thì dùng **Conditional Access + named locations** (Q108, Q142).

## 2. Lọc lưu lượng ra (outbound)

| Cách | Dùng khi |
|---|---|
| **NSG** + service tag (WindowsVirtualDesktop, AzureCloud, AzureMonitor…) | Cho phép endpoint bắt buộc rồi Deny Internet (Q35) |
| **Azure Firewall** + FQDN tag *WindowsVirtualDesktop*, *Office365* | Lọc theo FQDN, quản lý tập trung bằng Firewall Manager. Cần **DNS Proxy** cho network rule dùng FQDN. |
| **UDR 0.0.0.0/0 → firewall** | Ép mọi lưu lượng ra qua firewall (hub-spoke) |

![Mô hình hub-spoke: UDR ép lưu lượng ra Internet qua firewall, còn lưu lượng tới Azure Files đi private endpoint.](diagrams/outbound.svg)

Không lọc được bằng: RDP Properties, address space, IP configuration của NIC (Q26, Q36, Q37).

Endpoint đáng nhớ: **`azkms.core.windows.net:1688`** (kích hoạt Windows) (Q207).

## 3. DNS và kết nối nội bộ

- Session host **join domain** phải dùng DNS của AD. Đặt **DNS servers ở cấp VNet** trỏ về DC. Nên khai báo 2 DC để dự phòng, DC trong Azure để đầu tiên (Q14, Q277, Q327).
- Với Entra Domain Services: sau khi tạo managed domain, cập nhật DNS của VNet về 2 IP của managed domain (Q2).
- Kết nối on-prem: **VPN gateway** (trong subnet **GatewaySubnet**) + **local network gateway** + connection **Site-to-site (IPsec)** (Q259). Thêm dải on-prem mới thì sửa **address space của local network gateway** (Q60).
- Subnet chiếm hết address space thì phải **thêm address space cho VNet** trước rồi mới tạo GatewaySubnet (Q52).

## 4. Peering, private endpoint, service endpoint

| Nhu cầu | Giải pháp |
|---|---|
| VM ↔ VM ở VNet/region khác qua backbone | **VNet peering** (global peering khác region) (Q214) |
| Session host → Storage/Azure Files qua IP private, khác region được | **Private endpoint** (+ private DNS zone `privatelink.file.core.windows.net`) |
| Session host → Storage cùng region, đi đường backbone tối ưu | **Service endpoint** Microsoft.Storage (Q319) |
| Bắc cầu VNet1 → VNet2 → VNet3 | Peering **không bắc cầu**. Cần NVA/gateway + UDR (Q262) |

## 5. Private Link cho AVD

| Sub-resource | Gắn với | Dùng cho |
|---|---|---|
| **connection** | **Host pool** | Lưu lượng RDP/agent |
| **feed** | **Workspace** | Tải danh sách tài nguyên |
| **global** | Một workspace (nên dùng workspace placeholder riêng) | Khám phá feed lần đầu, mỗi deployment một cái |

Trước tiên phải **re-register resource provider Microsoft.DesktopVirtualization** (Q263, Q267). Số endpoint tối thiểu: mỗi host pool một endpoint *connection* (Q316).

## 6. RDP Shortpath và QoS

- **RDP Shortpath**: chuyển lưu lượng RDP sang **UDP trực tiếp**.
  - *Managed networks*: client có đường riêng tới host (VPN/ExpressRoute), host lắng nghe UDP 3390.
  - *Public networks*: dùng STUN/TURN.
  - **Web client không hỗ trợ** Shortpath (Q213).
- Firewall trên host cho Shortpath: chương trình **svchost.exe** (dịch vụ TermService) (Q155).
- **QoS** cần **RDP Shortpath trước** (Q232, Q256). Dùng DSCP **46 (EF)** gắn cho **svchost.exe** (Q239).

## 7. Băng thông và độ trễ

| Workload (tham khảo cho đề) | Băng thông mỗi phiên |
|---|---|
| Light | 1,5 Mbps |
| Medium | 3 Mbps |
| Heavy | 5 Mbps |
| Power | 15 Mbps |

Chỉ tính người dùng **đi qua đường truyền đang xét**. Người làm ở nhà không qua VPN thì không tính vào băng thông văn phòng (Q13: 10 × 1,5 + 5 × 3 + 5 × 5 = 55 Mbps).

Chọn region có độ trễ thấp: **Azure Virtual Desktop Experience Estimator** (công cụ cũ, có trong đề) (Q9). Sau khi triển khai thì xem *Connection quality* trong Insights.

## 8. Quản trị viên truy cập VM

- **Azure Bastion**: RDP ngay trên portal, VM không cần public IP (Q105, Q130). Một Bastion phục vụ được các VNet đã peering (Q282).
- Dùng **mstsc/Azure CLI** (`az network bastion rdp`) cần **Standard SKU + Native client support** (Q82, Q169).
- **JIT VM access**: thuộc **Defender for Servers Plan 2**, cần **NSG** (trên NIC hoặc subnet) (Q80, Q89).
