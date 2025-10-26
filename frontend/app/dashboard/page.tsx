'use client'

import { useQuery } from '@tanstack/react-query'
import { useRouter } from 'next/navigation'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Navbar } from '@/components/navbar'
import { tradingApi, type WalletSummary } from '@/lib/api'
import { formatCurrency, formatPnL, formatAddress, getTimeAgo } from '@/lib/utils'
import { Wallet, TrendingUp, TrendingDown, Activity, AlertCircle, ExternalLink } from 'lucide-react'
import { useEffect } from 'react'
import { useAuthStore } from '@/lib/store'

export default function DashboardPage() {
  const router = useRouter()
  const { isAuthenticated } = useAuthStore()

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/login')
    }
  }, [isAuthenticated, router])

  const { data: dashboard, isLoading, error } = useQuery({
    queryKey: ['dashboard'],
    queryFn: tradingApi.getDashboard,
    refetchInterval: 15000, // Refresh every 15 seconds
  })

  if (!isAuthenticated) {
    return null
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-slate-50">
        <Navbar />
        <div className="container mx-auto py-8 px-4">
          <p className="text-center text-muted-foreground">Loading dashboard...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-slate-50">
        <Navbar />
        <div className="container mx-auto py-8 px-4">
          <Card className="border-destructive">
            <CardContent className="pt-6">
              <div className="flex items-center gap-2 text-destructive">
                <AlertCircle className="h-5 w-5" />
                <p>Failed to load dashboard data</p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    )
  }

  const totalUnrealized = formatPnL(dashboard?.total_unrealized_pnl)
  const totalRealized = formatPnL(dashboard?.total_realized_pnl_24h)

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <div className="container mx-auto py-8 px-4">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold">Dashboard</h1>
            {dashboard?.last_updated && (
              <p className="text-sm text-muted-foreground mt-1">
                Last updated: {getTimeAgo(new Date(dashboard.last_updated))}
              </p>
            )}
          </div>
          <Button onClick={() => router.push('/profile')}>
            Manage Wallets
          </Button>
        </div>

        {/* Summary Cards */}
        <div className="grid gap-6 md:grid-cols-3 mb-8">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Account Value</CardTitle>
              <Wallet className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {formatCurrency(dashboard?.total_account_value)}
              </div>
              <p className="text-xs text-muted-foreground">
                Across {dashboard?.wallets.length || 0} wallet(s)
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Unrealized P&L</CardTitle>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className={`text-2xl font-bold ${totalUnrealized.color}`}>
                {totalUnrealized.formatted}
              </div>
              <p className="text-xs text-muted-foreground">
                Open positions
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Realized P&L (24h)</CardTitle>
              <Activity className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className={`text-2xl font-bold ${totalRealized.color}`}>
                {totalRealized.formatted}
              </div>
              <p className="text-xs text-muted-foreground">
                Last 24 hours
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Wallets List */}
        <Card>
          <CardHeader>
            <CardTitle>Wallets</CardTitle>
            <CardDescription>
              Click on a wallet to view detailed positions and trading history
            </CardDescription>
          </CardHeader>
          <CardContent>
            {!dashboard?.wallets || dashboard.wallets.length === 0 ? (
              <div className="text-center py-12">
                <Wallet className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
                <p className="text-muted-foreground mb-4">No wallets added yet</p>
                <Button onClick={() => router.push('/profile')}>
                  Add Your First Wallet
                </Button>
              </div>
            ) : (
              <div className="space-y-4">
                {dashboard.wallets.map((wallet: WalletSummary) => {
                  const unrealizedPnL = formatPnL(wallet.unrealized_pnl)
                  const realizedPnL = formatPnL(wallet.realized_pnl_24h)

                  return (
                    <Card
                      key={wallet.wallet_id}
                      className="cursor-pointer hover:bg-slate-50 transition-colors"
                      onClick={() => router.push(`/wallet/${wallet.wallet_id}`)}
                    >
                      <CardContent className="pt-6">
                        {wallet.error ? (
                          <div className="flex items-center justify-between">
                            <div>
                              <p className="font-semibold">
                                {wallet.nickname || 'Unnamed Wallet'}
                              </p>
                              <p className="text-sm text-muted-foreground font-mono">
                                {formatAddress(wallet.address)}
                              </p>
                            </div>
                            <div className="flex items-center gap-2 text-destructive">
                              <AlertCircle className="h-4 w-4" />
                              <span className="text-sm">Error loading data</span>
                            </div>
                          </div>
                        ) : (
                          <div className="grid gap-4 md:grid-cols-5">
                            <div className="md:col-span-2">
                              <p className="font-semibold">
                                {wallet.nickname || 'Unnamed Wallet'}
                              </p>
                              <p className="text-sm text-muted-foreground font-mono">
                                {formatAddress(wallet.address)}
                              </p>
                            </div>
                            <div>
                              <p className="text-sm text-muted-foreground">Account Value</p>
                              <p className="font-semibold">
                                {formatCurrency(wallet.account_value)}
                              </p>
                            </div>
                            <div>
                              <p className="text-sm text-muted-foreground">Unrealized P&L</p>
                              <p className={`font-semibold ${unrealizedPnL.color}`}>
                                {unrealizedPnL.formatted}
                              </p>
                            </div>
                            <div className="flex items-center justify-between">
                              <div>
                                <p className="text-sm text-muted-foreground">24h P&L</p>
                                <p className={`font-semibold ${realizedPnL.color}`}>
                                  {realizedPnL.formatted}
                                </p>
                              </div>
                              <ExternalLink className="h-4 w-4 text-muted-foreground" />
                            </div>
                          </div>
                        )}
                      </CardContent>
                    </Card>
                  )
                })}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

