// Experiment 47 (deneyler/47_iha_kirsal_2026-12-03/KURALLAR.md): UAV base stations.
// A UAV is an extra eNB (isotropic antenna, own Tx power) listed in --uavs. Every UAV-UE link uses the
// Al-Hourani et al. 2014 air-to-ground model: free-space loss + eta_LoS or eta_NLoS, the LoS state drawn per UE
// with P_LoS = 1 / (1 + a exp(-b (theta - a))), theta = elevation angle in degrees, from the UE's own uniform
// number (column uav_u of the UE file, the same number the fast model uses). Without --uavs nothing changes.
#ifndef EXPERIMENT47_UAV_SUPPORT_H
#define EXPERIMENT47_UAV_SUPPORT_H

#include "ns3/mobility-model.h"

#include <cmath>
#include <unordered_map>
#include <unordered_set>

namespace e47 {
inline double g_a = 4.88, g_b = 0.43, g_etaLos = 0.1, g_etaNlos = 21.0;   // suburban

inline std::unordered_set<const ns3::MobilityModel*>& Uavs()
{
    static std::unordered_set<const ns3::MobilityModel*> s;
    return s;
}

inline std::unordered_map<const ns3::MobilityModel*, double>& UeU()
{
    static std::unordered_map<const ns3::MobilityModel*, double> m;
    return m;
}

inline bool IsUav(const ns3::MobilityModel* m)
{
    return !Uavs().empty() && Uavs().count(m);
}

// Path loss (dB) between a UAV and a UE.
inline double AirToGroundLoss(double fHz, const ns3::Vector& uav, const ns3::Vector& ue, const ns3::MobilityModel* ueM)
{
    const double d2 = std::max(std::hypot(uav.x - ue.x, uav.y - ue.y), 1.0);
    const double dz = uav.z - ue.z;
    const double d3 = std::sqrt(d2 * d2 + dz * dz);
    const double theta = std::atan2(dz, d2) * 180.0 / M_PI;
    const double pLos = 1.0 / (1.0 + g_a * std::exp(-g_b * (theta - g_a)));
    auto it = UeU().find(ueM);
    const double u = it != UeU().end() ? it->second : 0.5;
    const double fspl = 20.0 * std::log10(4.0 * M_PI * d3 * fHz / 299792458.0);
    return fspl + (u < pLos ? g_etaLos : g_etaNlos);
}
} // namespace e47
#endif
