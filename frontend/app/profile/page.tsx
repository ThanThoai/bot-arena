'use client'

import { useState, useEffect } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { useToast } from '@/components/ui/use-toast'
import { authApi, userApi, walletApi, type Wallet } from '@/lib/api'
import { useAuthStore } from '@/lib/store'
import { Navbar } from '@/components/navbar'
import { Trash2, Plus } from 'lucide-react'
import { formatAddress } from '@/lib/utils'

export default function ProfilePage() {
  const { toast } = useToast()
  const { user, setUser } = useAuthStore()
  const queryClient = useQueryClient()
  
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [avatarFile, setAvatarFile] = useState<File | null>(null)
  const [newWalletAddress, setNewWalletAddress] = useState('')
  const [newWalletNickname, setNewWalletNickname] = useState('')

  // Fetch current user data
  const { data: userData } = useQuery({
    queryKey: ['user'],
    queryFn: authApi.getMe,
    initialData: user || undefined,
  })

  // Fetch wallets
  const { data: wallets = [], isLoading: walletsLoading } = useQuery({
    queryKey: ['wallets'],
    queryFn: walletApi.getWallets,
  })

  useEffect(() => {
    if (userData) {
      setUsername(userData.username)
      setEmail(userData.email || '')
      setUser(userData)
    }
  }, [userData, setUser])

  // Update profile mutation
  const updateProfileMutation = useMutation({
    mutationFn: userApi.updateProfile,
    onSuccess: (data) => {
      setUser(data)
      queryClient.invalidateQueries({ queryKey: ['user'] })
      toast({
        title: 'Success',
        description: 'Profile updated successfully',
      })
    },
    onError: (error: any) => {
      toast({
        variant: 'destructive',
        title: 'Error',
        description: error.response?.data?.detail || 'Failed to update profile',
      })
    },
  })

  // Upload avatar mutation
  const uploadAvatarMutation = useMutation({
    mutationFn: userApi.uploadAvatar,
    onSuccess: (data) => {
      setUser(data)
      queryClient.invalidateQueries({ queryKey: ['user'] })
      setAvatarFile(null)
      toast({
        title: 'Success',
        description: 'Avatar uploaded successfully',
      })
    },
    onError: (error: any) => {
      toast({
        variant: 'destructive',
        title: 'Error',
        description: error.response?.data?.detail || 'Failed to upload avatar',
      })
    },
  })

  // Add wallet mutation
  const addWalletMutation = useMutation({
    mutationFn: walletApi.createWallet,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['wallets'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard'] })
      setNewWalletAddress('')
      setNewWalletNickname('')
      toast({
        title: 'Success',
        description: 'Wallet added successfully',
      })
    },
    onError: (error: any) => {
      toast({
        variant: 'destructive',
        title: 'Error',
        description: error.response?.data?.detail || 'Failed to add wallet',
      })
    },
  })

  // Delete wallet mutation
  const deleteWalletMutation = useMutation({
    mutationFn: walletApi.deleteWallet,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['wallets'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard'] })
      toast({
        title: 'Success',
        description: 'Wallet removed successfully',
      })
    },
    onError: (error: any) => {
      toast({
        variant: 'destructive',
        title: 'Error',
        description: error.response?.data?.detail || 'Failed to remove wallet',
      })
    },
  })

  const handleProfileSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    updateProfileMutation.mutate({ username, email: email || undefined })
  }

  const handleAvatarUpload = () => {
    if (avatarFile) {
      uploadAvatarMutation.mutate(avatarFile)
    }
  }

  const handleAddWallet = (e: React.FormEvent) => {
    e.preventDefault()
    if (newWalletAddress) {
      addWalletMutation.mutate({
        address: newWalletAddress,
        nickname: newWalletNickname || undefined,
      })
    }
  }

  const handleDeleteWallet = (walletId: string) => {
    if (confirm('Are you sure you want to remove this wallet?')) {
      deleteWalletMutation.mutate(walletId)
    }
  }

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <div className="container mx-auto py-8 px-4">
        <h1 className="text-3xl font-bold mb-8">Profile Settings</h1>
        
        <div className="grid gap-6 md:grid-cols-2">
          {/* Profile Information */}
          <Card>
            <CardHeader>
              <CardTitle>Profile Information</CardTitle>
              <CardDescription>Update your profile details</CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleProfileSubmit} className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="username">Username</Label>
                  <Input
                    id="username"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    required
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="email">Email (optional)</Label>
                  <Input
                    id="email"
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                  />
                </div>
                <Button
                  type="submit"
                  disabled={updateProfileMutation.isPending}
                >
                  {updateProfileMutation.isPending ? 'Updating...' : 'Update Profile'}
                </Button>
              </form>
            </CardContent>
          </Card>

          {/* Avatar Upload */}
          <Card>
            <CardHeader>
              <CardTitle>Avatar</CardTitle>
              <CardDescription>Upload a profile picture</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {userData?.avatar_url && (
                <div className="flex justify-center">
                  <img
                    src={`${process.env.NEXT_PUBLIC_API_URL}${userData.avatar_url}`}
                    alt="Avatar"
                    className="h-32 w-32 rounded-full object-cover"
                  />
                </div>
              )}
              <div className="space-y-2">
                <Label htmlFor="avatar">Choose Image</Label>
                <Input
                  id="avatar"
                  type="file"
                  accept="image/*"
                  onChange={(e) => setAvatarFile(e.target.files?.[0] || null)}
                />
              </div>
              <Button
                onClick={handleAvatarUpload}
                disabled={!avatarFile || uploadAvatarMutation.isPending}
              >
                {uploadAvatarMutation.isPending ? 'Uploading...' : 'Upload Avatar'}
              </Button>
            </CardContent>
          </Card>
        </div>

        {/* Wallet Management */}
        <Card className="mt-6">
          <CardHeader>
            <CardTitle>Wallet Addresses</CardTitle>
            <CardDescription>
              Manage your Hyperliquid wallet addresses
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* Add New Wallet */}
            <form onSubmit={handleAddWallet} className="space-y-4">
              <div className="grid gap-4 md:grid-cols-2">
                <div className="space-y-2">
                  <Label htmlFor="address">Wallet Address</Label>
                  <Input
                    id="address"
                    placeholder="0x..."
                    value={newWalletAddress}
                    onChange={(e) => setNewWalletAddress(e.target.value)}
                    required
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="nickname">Nickname (optional)</Label>
                  <Input
                    id="nickname"
                    placeholder="Main Wallet"
                    value={newWalletNickname}
                    onChange={(e) => setNewWalletNickname(e.target.value)}
                  />
                </div>
              </div>
              <Button
                type="submit"
                disabled={addWalletMutation.isPending}
              >
                <Plus className="mr-2 h-4 w-4" />
                {addWalletMutation.isPending ? 'Adding...' : 'Add Wallet'}
              </Button>
            </form>

            {/* Wallet List */}
            <div className="space-y-2">
              <Label>Your Wallets</Label>
              {walletsLoading ? (
                <p className="text-sm text-muted-foreground">Loading wallets...</p>
              ) : wallets.length === 0 ? (
                <p className="text-sm text-muted-foreground">No wallets added yet</p>
              ) : (
                <div className="space-y-2">
                  {wallets.map((wallet: Wallet) => (
                    <div
                      key={wallet.id}
                      className="flex items-center justify-between rounded-lg border p-4"
                    >
                      <div>
                        <p className="font-medium">
                          {wallet.nickname || 'Unnamed Wallet'}
                        </p>
                        <p className="text-sm text-muted-foreground font-mono">
                          {formatAddress(wallet.address)}
                        </p>
                      </div>
                      <Button
                        variant="destructive"
                        size="icon"
                        onClick={() => handleDeleteWallet(wallet.id)}
                        disabled={deleteWalletMutation.isPending}
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

