import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  RefreshControl,
  ActivityIndicator,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../../contexts/AuthContext';
import api from '../../utils/api';
import { router } from 'expo-router';

interface DashboardStats {
  new_leads_today: number;
  follow_ups_today: number;
  site_visits_today: number;
  active_deals: number;
  closed_deals_month: number;
  properties_available: number;
  total_bookings_month: number;
  commission_earned_month: number;
}

export default function HomeScreen() {
  const { user } = useAuth();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await api.get('/dashboard/stats');
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    fetchStats();
  };

  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return 'Good Morning';
    if (hour < 18) return 'Good Afternoon';
    return 'Good Evening';
  };

  const formatCurrency = (amount: number) => {
    if (amount >= 10000000) return `₹${(amount / 10000000).toFixed(2)}Cr`;
    if (amount >= 100000) return `₹${(amount / 100000).toFixed(2)}L`;
    return `₹${amount.toLocaleString()}`;
  };

  const StatCard = ({ title, value, icon, color, onPress, isSmall }: any) => (
    <TouchableOpacity
      style={[styles.statCard, { borderLeftColor: color }, isSmall && styles.statCardSmall]}
      onPress={onPress}
    >
      <View style={styles.statHeader}>
        <View style={[styles.iconContainer, { backgroundColor: color + '20' }]}>
          <Ionicons name={icon} size={isSmall ? 20 : 24} color={color} />
        </View>
        <Text style={[styles.statValue, isSmall && styles.statValueSmall]}>{value}</Text>
      </View>
      <Text style={[styles.statTitle, isSmall && styles.statTitleSmall]}>{title}</Text>
    </TouchableOpacity>
  );

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#2563eb" />
      </View>
    );
  }

  return (
    <ScrollView
      style={styles.container}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
      }
    >
      <View style={styles.header}>
        <View>
          <Text style={styles.greeting}>{getGreeting()},</Text>
          <Text style={styles.userName}>{user?.name}</Text>
        </View>
        <View style={styles.roleContainer}>
          <Text style={styles.roleText}>{user?.role?.toUpperCase()}</Text>
        </View>
      </View>

      <View style={styles.statsContainer}>
        <Text style={styles.sectionTitle}>Today's Overview</Text>
        <StatCard
          title="New Leads Today"
          value={stats?.new_leads_today || 0}
          icon="add-circle"
          color="#10b981"
          onPress={() => router.push('/(tabs)/leads')}
        />
        <StatCard
          title="Follow-ups Today"
          value={stats?.follow_ups_today || 0}
          icon="time"
          color="#f59e0b"
          onPress={() => router.push('/(tabs)/leads')}
        />
        <StatCard
          title="Site Visits Today"
          value={stats?.site_visits_today || 0}
          icon="location"
          color="#8b5cf6"
          onPress={() => router.push('/site-visits')}
        />

        <Text style={[styles.sectionTitle, styles.sectionMargin]}>Sales Overview</Text>
        <View style={styles.row}>
          <View style={styles.halfWidth}>
            <StatCard
              title="Active Deals"
              value={stats?.active_deals || 0}
              icon="trending-up"
              color="#3b82f6"
              onPress={() => router.push('/(tabs)/leads')}
              isSmall
            />
          </View>
          <View style={styles.halfWidth}>
            <StatCard
              title="Closed This Month"
              value={stats?.closed_deals_month || 0}
              icon="checkmark-circle"
              color="#06b6d4"
              onPress={() => router.push('/(tabs)/leads')}
              isSmall
            />
          </View>
        </View>

        <Text style={[styles.sectionTitle, styles.sectionMargin]}>Property & Bookings</Text>
        <View style={styles.row}>
          <View style={styles.halfWidth}>
            <StatCard
              title="Properties Available"
              value={stats?.properties_available || 0}
              icon="home"
              color="#ec4899"
              onPress={() => router.push('/(tabs)/properties')}
              isSmall
            />
          </View>
          <View style={styles.halfWidth}>
            <StatCard
              title="Bookings This Month"
              value={stats?.total_bookings_month || 0}
              icon="document-text"
              color="#14b8a6"
              onPress={() => router.push('/bookings')}
              isSmall
            />
          </View>
        </View>

        <StatCard
          title="Commission Earned This Month"
          value={formatCurrency(stats?.commission_earned_month || 0)}
          icon="wallet"
          color="#f97316"
          onPress={() => router.push('/bookings')}
        />
      </View>

      <View style={styles.quickActions}>
        <Text style={styles.sectionTitle}>Quick Actions</Text>
        <TouchableOpacity
          style={styles.actionButton}
          onPress={() => router.push('/add-lead')}
        >
          <Ionicons name="person-add" size={20} color="#fff" />
          <Text style={styles.actionButtonText}>Add New Lead</Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.actionButton, { backgroundColor: '#8b5cf6' }]}
          onPress={() => router.push('/add-property')}
        >
          <Ionicons name="home" size={20} color="#fff" />
          <Text style={styles.actionButtonText}>Add Property</Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.actionButton, { backgroundColor: '#10b981' }]}
          onPress={() => router.push('/property-search')}
        >
          <Ionicons name="search" size={20} color="#fff" />
          <Text style={styles.actionButtonText}>Search Properties</Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.actionButton, { backgroundColor: '#3b82f6' }]}
          onPress={() => router.push('/import-leads')}
        >
          <Ionicons name="cloud-upload" size={20} color="#fff" />
          <Text style={styles.actionButtonText}>Import Leads (Excel)</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f9fafb',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#f9fafb',
  },
  header: {
    backgroundColor: '#2563eb',
    padding: 24,
    paddingTop: 16,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  greeting: {
    fontSize: 16,
    color: '#bfdbfe',
  },
  userName: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    marginTop: 4,
  },
  roleContainer: {
    backgroundColor: '#1e40af',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 12,
  },
  roleText: {
    color: '#fff',
    fontSize: 12,
    fontWeight: '600',
  },
  statsContainer: {
    padding: 16,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 12,
  },
  sectionMargin: {
    marginTop: 16,
  },
  statCard: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    borderLeftWidth: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  statCardSmall: {
    padding: 12,
  },
  statHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  iconContainer: {
    width: 48,
    height: 48,
    borderRadius: 24,
    justifyContent: 'center',
    alignItems: 'center',
  },
  statValue: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  statValueSmall: {
    fontSize: 24,
  },
  statTitle: {
    fontSize: 14,
    color: '#6b7280',
    fontWeight: '500',
  },
  statTitleSmall: {
    fontSize: 12,
  },
  row: {
    flexDirection: 'row',
    gap: 12,
  },
  halfWidth: {
    flex: 1,
  },
  quickActions: {
    padding: 16,
  },
  actionButton: {
    backgroundColor: '#2563eb',
    borderRadius: 12,
    padding: 16,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 12,
  },
  actionButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
    marginLeft: 8,
  },
});