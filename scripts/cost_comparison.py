"""Compare DynamoDB On-Demand vs Provisioned Capacity monthly costs (us-east-1)."""

from dataclasses import dataclass

HOURS_PER_MONTH = 730
ON_DEMAND_READ_PER_MILLION = 0.25
ON_DEMAND_WRITE_PER_MILLION = 1.25
PROVISIONED_RCU_PER_HOUR = 0.00013
PROVISIONED_WCU_PER_HOUR = 0.00065
STORAGE_PER_GB_MONTH = 0.25

# Base Table + GSI1 + GSI2 -> each write touches up to 3 write units
GSI_WRITE_MULTIPLIER = 3


@dataclass(frozen=True)
class TrafficScenario:
    name: str
    monthly_reads: int
    monthly_writes: int
    provisioned_rcu: int
    provisioned_wcu: int
    storage_gb: float = 0.02


SCENARIOS: tuple[TrafficScenario, ...] = (
    TrafficScenario("1. Dev / Lab (Low, Periodic)", 50_000, 15_000, provisioned_rcu=3, provisioned_wcu=3),
    TrafficScenario("2. Bursty (Flash Sale Spikes)", 1_500_000, 300_000, provisioned_rcu=25, provisioned_wcu=25),
    TrafficScenario("3. High Steady (24/7 Production)", 30_000_000, 5_000_000, provisioned_rcu=15, provisioned_wcu=20),
)


def calculate_costs(s: TrafficScenario) -> tuple[float, float]:
    """Return (on_demand_usd, provisioned_usd) monthly cost estimates."""
    storage_cost = s.storage_gb * STORAGE_PER_GB_MONTH
    effective_writes = s.monthly_writes * GSI_WRITE_MULTIPLIER

    on_demand_usd = (
        (s.monthly_reads / 1_000_000) * ON_DEMAND_READ_PER_MILLION
        + (effective_writes / 1_000_000) * ON_DEMAND_WRITE_PER_MILLION
        + storage_cost
    )
    provisioned_usd = (
        s.provisioned_rcu * PROVISIONED_RCU_PER_HOUR * HOURS_PER_MONTH
        + s.provisioned_wcu * PROVISIONED_WCU_PER_HOUR * HOURS_PER_MONTH
        + storage_cost
    )
    return on_demand_usd, provisioned_usd


def main() -> None:
    print("DynamoDB Cost Comparison (us-east-1, Base Table + GSI1 + GSI2)")
    print("-" * 82)
    print(f"{'Scenario':34s} | {'On-Demand':>12s} | {'Provisioned':>12s} | {'Recommended':>15s}")
    print("-" * 82)
    for sc in SCENARIOS:
        od, prov = calculate_costs(sc)
        rec = "On-Demand" if od <= prov else "Provisioned"
        print(f"{sc.name:34s} | ${od:10.2f} | ${prov:10.2f} | {rec:>15s}")
    print("-" * 82)


if __name__ == "__main__":
    main()
