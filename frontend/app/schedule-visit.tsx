import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TextInput,
  TouchableOpacity,
  KeyboardAvoidingView,
  Platform,
  Alert,
  ActivityIndicator,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { router, useLocalSearchParams } from 'expo-router';
import api from '../utils/api';
import { Picker } from '@react-native-picker/picker';

export default function ScheduleVisitScreen() {
  const { propertyId, propertyName, leadId, leadName } = useLocalSearchParams();
  const [leads, setLeads] = useState<any[]>([]);
  const [properties, setProperties] = useState<any[]>([]);
  const [selectedLead, setSelectedLead] = useState(leadId as string || '');
  const [selectedProperty, setSelectedProperty] = useState(propertyId as string || '');
  const [visitDate, setVisitDate] = useState('');
  const [visitTime, setVisitTime] = useState('');
  const [loading, setLoading] = useState(false);
  const [dataLoading, setDataLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [leadsRes, propsRes] = await Promise.all([
        api.get('/leads'),
        api.get('/properties'),
      ]);
      setLeads(leadsRes.data);
      setProperties(propsRes.data);
    } catch (error) {
      console.error('Error fetching data:', error);
      Alert.alert('Error', 'Failed to load data');
    } finally {
      setDataLoading(false);
    }
  };

  const handleSubmit = async () => {
    if (!selectedLead || !selectedProperty || !visitDate || !visitTime) {
      Alert.alert('Error', 'Please fill all fields');
      return;
    }

    setLoading(true);
    try {
      const scheduledDateTime = new Date(`${visitDate}T${visitTime}`);

      await api.post('/site-visits', {
        lead_id: selectedLead,
        property_id: selectedProperty,
        scheduled_date: scheduledDateTime.toISOString(),
        status: 'scheduled',
      });

      Alert.alert('Success', 'Site visit scheduled successfully');
      router.back();
    } catch (error: any) {
      console.error('Error scheduling visit:', error);
      Alert.alert('Error', error.response?.data?.detail || 'Failed to schedule visit');
    } finally {
      setLoading(false);
    }
  };

  if (dataLoading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#8b5cf6" />
      </View>
    );
  }

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()} style={styles.backButton}>
          <Ionicons name="arrow-back" size={24} color="#fff" />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>Schedule Site Visit</Text>
        <View style={{ width: 24 }} />
      </View>

      <ScrollView style={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.form}>
          <View style={styles.inputGroup}>
            <Text style={styles.label}>Select Lead *</Text>
            <View style={styles.pickerContainer}>
              <Picker
                selectedValue={selectedLead}
                onValueChange={setSelectedLead}
                style={styles.picker}
                enabled={!leadId}
              >
                <Picker.Item label="Select a lead" value="" />
                {leads.map((lead) => (
                  <Picker.Item
                    key={lead.id}
                    label={`${lead.name} (${lead.phone})`}
                    value={lead.id}
                  />
                ))}
              </Picker>
            </View>
          </View>

          <View style={styles.inputGroup}>
            <Text style={styles.label}>Select Property *</Text>
            <View style={styles.pickerContainer}>
              <Picker
                selectedValue={selectedProperty}
                onValueChange={setSelectedProperty}
                style={styles.picker}
                enabled={!propertyId}
              >
                <Picker.Item label="Select a property" value="" />
                {properties.map((prop) => (
                  <Picker.Item
                    key={prop.id}
                    label={`${prop.name} - ${prop.location}`}
                    value={prop.id}
                  />
                ))}
              </Picker>
            </View>
          </View>

          <View style={styles.inputGroup}>
            <Text style={styles.label}>Visit Date *</Text>
            <TextInput
              style={styles.input}
              value={visitDate}
              onChangeText={setVisitDate}
              placeholder="YYYY-MM-DD"
            />
            <Text style={styles.hint}>Format: YYYY-MM-DD (e.g., 2026-01-30)</Text>
          </View>

          <View style={styles.inputGroup}>
            <Text style={styles.label}>Visit Time *</Text>
            <TextInput
              style={styles.input}
              value={visitTime}
              onChangeText={setVisitTime}
              placeholder="HH:MM (24-hour format)"
            />
            <Text style={styles.hint}>Format: HH:MM (e.g., 14:30)</Text>
          </View>
        </View>

        <TouchableOpacity
          style={[styles.submitButton, loading && styles.submitButtonDisabled]}
          onPress={handleSubmit}
          disabled={loading}
        >
          {loading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <>
              <Ionicons name="calendar" size={20} color="#fff" />
              <Text style={styles.submitButtonText}>Schedule Visit</Text>
            </>
          )}
        </TouchableOpacity>
      </ScrollView>
    </KeyboardAvoidingView>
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
    backgroundColor: '#8b5cf6',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingTop: 48,
    paddingBottom: 16,
    paddingHorizontal: 16,
  },
  backButton: {
    padding: 4,
  },
  headerTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
  },
  content: {
    flex: 1,
  },
  form: {
    padding: 16,
  },
  inputGroup: {
    marginBottom: 20,
  },
  label: {
    fontSize: 14,
    fontWeight: '600',
    color: '#374151',
    marginBottom: 8,
  },
  input: {
    backgroundColor: '#fff',
    borderWidth: 1,
    borderColor: '#e5e7eb',
    borderRadius: 8,
    paddingHorizontal: 16,
    paddingVertical: 12,
    fontSize: 16,
    color: '#1f2937',
  },
  pickerContainer: {
    backgroundColor: '#fff',
    borderWidth: 1,
    borderColor: '#e5e7eb',
    borderRadius: 8,
    overflow: 'hidden',
  },
  picker: {
    height: 50,
  },
  hint: {
    fontSize: 12,
    color: '#6b7280',
    marginTop: 4,
  },
  submitButton: {
    backgroundColor: '#8b5cf6',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 16,
    borderRadius: 12,
    margin: 16,
    marginTop: 8,
  },
  submitButtonDisabled: {
    opacity: 0.6,
  },
  submitButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
    marginLeft: 8,
  },
});