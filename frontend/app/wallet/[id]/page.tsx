'use client'

import { useQuery } from '@tanstack/react-query'
import { useRouter, useParams } from 'next/navigation'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Navbar } from '@/components/navbar'
import { tradingApi, type Position, type Fill } from '@/lib/api'
import { formatCurrency, formatPnL, formatNumber, getTimeAgo } from '@/lib/utils'
import { ArrowLeft, TrendingUp, TrendingDown, Activity, AlertCircle } from 'lucide-react'
import { format } from 'date-fns'

export default function WalletDetailPage() {
  const router = useRouter()
  const params = useParams()
  const walletId = params.id as string

  const { data: walletDetail, isLoading, error } = useQuery({
    queryKey: ['wallet-detail', walletId],
    queryFn: () => tradingApi.getWalletDetail(walletId),
    refetchInterval: 15000, // Refresh every 15 seconds
  })

  if (isLoading) {
    return (
      <div className="min-h-screen bg-slate-50">
        <Navbar />
        <div className="container mx-auto py-8 px-4">
          <p className="text-center text-muted-foreground">Loading wallet details...</p>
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
                <p>Failed to load wallet details</p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    )
  }

  const wallet = walletDetail?.wallet
  const unrealizedPnL = formatPnL(wallet?.unrealized_pnl)
  const realizedPnL = formatPnL(wallet?.realized_pnl_24h)

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <div className="container mx-auto py-8 px-4">
        <div className="mb-8">
          <Button
            variant="ghost"
            onClick={() => router.push('/dashboard')}
            className="mb-4"
          >
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Dashboard
          </Button>
          
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold">
                {wallet?.nickname || 'Wallet Details'}
              </h1>
              <p className="text-sm text-muted-foreground font-mono mt-1">
                {wallet?.address}
              </p>
              {walletDetail?.last_updated && (
                <p className="text-sm text-muted-foreground mt-1">
                  Last updated: {getTimeAgo(new Date(walletDetail.last_updated))}
                </p>
              )}
            </div>
          </div>
        </div>

        {/* Summary Cards */}
        <div className="grid gap-6 md:grid-cols-4 mb-8">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium">Account Value</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {formatCurrency(wallet?.account_value)}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium">Unrealized P&L</CardTitle>
            </CardHeader>
            <CardContent>
              <div className={`text-2xl font-bold ${unrealizedPnL.color}`}>
                {unrealizedPnL.formatted}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium">Realized P&L (24h)</CardTitle>
            </CardHeader>
            <CardContent>
              <div className={`text-2xl font-bold ${realizedPnL.color}`}>
                {realizedPnL.formatted}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium">Open Positions</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {walletDetail?.open_positions?.length || 0}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Account State */}
        {walletDetail?.account_state && (
          <Card className="mb-8">
            <CardHeader>
              <CardTitle>Account State</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid gap-4 md:grid-cols-4">
                <div>
                  <p className="text-sm text-muted-foreground">Total Margin Used</p>
                  <p className="text-lg font-semibold">
                    {formatCurrency(walletDetail.account_state.total_margin_used)}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Total Position Value</p>
                  <p className="text-lg font-semibold">
                    {formatCurrency(walletDetail.account_state.total_ntl_pos)}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Total Raw USD</p>
                  <p className="text-lg font-semibold">
                    {formatCurrency(walletDetail.account_state.total_raw_usd)}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Withdrawable</p>
                  <p className="text-lg font-semibold">
                    {formatCurrency(walletDetail.account_state.withdrawable)}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Open Positions */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle>Open Positions</CardTitle>
            <CardDescription>
              Current active trading positions
            </CardDescription>
          </CardHeader>
          <CardContent>
            {!walletDetail?.open_positions || walletDetail.open_positions.length === 0 ? (
              <p className="text-center text-muted-foreground py-8">
                No open positions
              </p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b text-left">
                      <th className="pb-3 font-medium">Coin</th>
                      <th className="pb-3 font-medium">Side</th>
                      <th className="pb-3 font-medium">Size</th>
                      <th className="pb-3 font-medium">Entry Price</th>
                      <th className="pb-3 font-medium">Position Value</th>
                      <th className="pb-3 font-medium">Unrealized P&L</th>
                      <th className="pb-3 font-medium">Leverage</th>
                    </tr>
                  </thead>
                  <tbody>
                    {walletDetail.open_positions.map((position: Position, index: number) => {
                      const pnl = formatPnL(position.unrealized_pnl)
                      return (
                        <tr key={index} className="border-b">
                          <td className="py-3 font-medium">{position.coin}</td>
                          <td className="py-3">
                            <span
                              className={`px-2 py-1 rounded text-xs font-medium ${
                                position.side === 'long'
                                  ? 'bg-profit/10 text-profit'
                                  : 'bg-loss/10 text-loss'
                              }`}
                            >
                              {position.side.toUpperCase()}
                            </span>
                          </td>
                          <td className="py-3">{formatNumber(position.szi)}</td>
                          <td className="py-3">{formatCurrency(position.entry_px)}</td>
                          <td className="py-3">{formatCurrency(position.position_value)}</td>
                          <td className={`py-3 font-semibold ${pnl.color}`}>
                            {pnl.formatted}
                          </td>
                          <td className="py-3">{position.leverage || 'N/A'}x</td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Recent Fills */}
        <Card>
          <CardHeader>
            <CardTitle>Recent Fills</CardTitle>
            <CardDescription>
              Trading history and closed positions
            </CardDescription>
          </CardHeader>
          <CardContent>
            {!walletDetail?.recent_fills || walletDetail.recent_fills.length === 0 ? (
              <p className="text-center text-muted-foreground py-8">
                No recent fills
              </p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b text-left">
                      <th className="pb-3 font-medium">Time</th>
                      <th className="pb-3 font-medium">Coin</th>
                      <th className="pb-3 font-medium">Side</th>
                      <th className="pb-3 font-medium">Price</th>
                      <th className="pb-3 font-medium">Size</th>
                      <th className="pb-3 font-medium">Closed P&L</th>
                      <th className="pb-3 font-medium">Fee</th>
                    </tr>
                  </thead>
                  <tbody>
                    {walletDetail.recent_fills.slice(0, 20).map((fill: Fill, index: number) => {
                      const pnl = formatPnL(fill.closed_pnl)
                      const fillDate = new Date(fill.time)
                      return (
                        <tr key={index} className="border-b">
                          <td className="py-3 text-sm">
                            {format(fillDate, 'MMM dd, HH:mm:ss')}
                          </td>
                          <td className="py-3 font-medium">{fill.coin}</td>
                          <td className="py-3">
                            <span
                              className={`px-2 py-1 rounded text-xs font-medium ${
                                fill.side === 'buy'
                                  ? 'bg-profit/10 text-profit'
                                  : 'bg-loss/10 text-loss'
                              }`}
                            >
                              {fill.side.toUpperCase()}
                            </span>
                          </td>
                          <td className="py-3">{formatCurrency(fill.px)}</td>
                          <td className="py-3">{formatNumber(fill.sz)}</td>
                          <td className={`py-3 font-semibold ${pnl.color}`}>
                            {pnl.formatted}
                          </td>
                          <td className="py-3">{formatCurrency(fill.fee)}</td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

