import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  ActivityIndicator,
  Alert,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { router } from 'expo-router';
import * as DocumentPicker from 'expo-document-picker';
import api from '../utils/api';

export default function ImportLeadsScreen() {
  const [file, setFile] = useState<any>(null);
  const [uploading, setUploading] = useState(false);
  const [downloadingTemplate, setDownloadingTemplate] = useState(false);

  const pickDocument = async () => {
    try {
      const result = await DocumentPicker.getDocumentAsync({
        type: ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'application/vnd.ms-excel'],
        copyToCacheDirectory: true,
      });

      if (!result.canceled && result.assets && result.assets.length > 0) {
        setFile(result.assets[0]);
      }
    } catch (error) {
      console.error('Error picking document:', error);
      Alert.alert('Error', 'Failed to pick file');
    }
  };

  const handleUpload = async () => {
    if (!file) {
      Alert.alert('No File', 'Please select an Excel file first');
      return;
    }

    setUploading(true);
    try {
      const formData = new FormData();
      
      // Create file object for upload
      const fileToUpload: any = {
        uri: file.uri,
        type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        name: file.name || 'leads.xlsx',
      };
      
      formData.append('file', fileToUpload);

      const response = await api.post('/leads/import-excel', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      const data = response.data;
      
      Alert.alert(
        'Success!',
        `Imported ${data.leads_created} leads successfully${data.errors ? `\n\nSome errors: ${data.errors.length}` : ''}`,
        [
          {
            text: 'OK',
            onPress: () => router.back(),
          },
        ]
      );
      
      setFile(null);
    } catch (error: any) {
      console.error('Upload error:', error);
      const errorMsg = error.response?.data?.detail || 'Failed to import leads';
      Alert.alert('Error', errorMsg);
    } finally {
      setUploading(false);
    }
  };

  const downloadTemplate = async () => {
    setDownloadingTemplate(true);
    try {
      const response = await api.get('/leads/download-template', {
        responseType: 'blob',
      });

      Alert.alert(
        'Template',
        'On mobile, please use the web version to download the template. You can access it from: Dashboard > Import Leads > Download Template button in your browser.',
        [{ text: 'OK' }]
      );
    } catch (error) {
      console.error('Download error:', error);
      Alert.alert('Info', 'Please download the template from web browser');
    } finally {
      setDownloadingTemplate(false);
    }
  };

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()} style={styles.backButton}>
          <Ionicons name="arrow-back" size={24} color="#fff" />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>Import Leads</Text>
        <View style={{ width: 24 }} />
      </View>

      <ScrollView style={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.infoCard}>
          <View style={styles.infoHeader}>
            <Ionicons name="information-circle" size={24} color="#3b82f6" />
            <Text style={styles.infoTitle}>How to Import</Text>
          </View>
          <Text style={styles.infoText}>1. Download the Excel template</Text>
          <Text style={styles.infoText}>2. Fill in lead details</Text>
          <Text style={styles.infoText}>3. Upload the completed file</Text>
          <Text style={styles.infoText}>4. All leads will be imported automatically</Text>
        </View>

        <View style={styles.requiredFieldsCard}>
          <Text style={styles.cardTitle}>Required Columns</Text>
          <View style={styles.fieldList}>
            <Text style={styles.fieldItem}>• Name</Text>
            <Text style={styles.fieldItem}>• Phone</Text>
            <Text style={styles.fieldItem}>• Budget</Text>
            <Text style={styles.fieldItem}>• Location</Text>
            <Text style={styles.fieldItem}>• Property Type (flat/villa/plot)</Text>
            <Text style={styles.fieldItem}>• Source (call/whatsapp/ad/referral)</Text>
          </View>
          <Text style={styles.cardTitle} style={{ marginTop: 16 }}>Optional Columns</Text>
          <View style={styles.fieldList}>
            <Text style={styles.fieldItem}>• Status</Text>
            <Text style={styles.fieldItem}>• Notes</Text>
            <Text style={styles.fieldItem}>• Follow Up Date</Text>
          </View>
        </View>

        <TouchableOpacity
          style={styles.templateButton}
          onPress={downloadTemplate}
          disabled={downloadingTemplate}
        >
          {downloadingTemplate ? (
            <ActivityIndicator color="#3b82f6" />
          ) : (
            <>
              <Ionicons name="download-outline" size={20} color="#3b82f6" />
              <Text style={styles.templateButtonText}>Download Template</Text>
            </>
          )}
        </TouchableOpacity>

        <View style={styles.uploadSection}>
          <Text style={styles.sectionTitle}>Upload Excel File</Text>
          
          {file ? (
            <View style={styles.fileCard}>
              <View style={styles.fileInfo}>
                <Ionicons name="document-text" size={24} color="#10b981" />
                <View style={styles.fileDetails}>
                  <Text style={styles.fileName}>{file.name}</Text>
                  <Text style={styles.fileSize}>
                    {(file.size / 1024).toFixed(2)} KB
                  </Text>
                </View>
              </View>
              <TouchableOpacity onPress={() => setFile(null)}>
                <Ionicons name="close-circle" size={24} color="#ef4444" />
              </TouchableOpacity>
            </View>
          ) : (
            <TouchableOpacity style={styles.uploadBox} onPress={pickDocument}>
              <Ionicons name="cloud-upload-outline" size={48} color="#9ca3af" />
              <Text style={styles.uploadText}>Tap to select Excel file</Text>
              <Text style={styles.uploadHint}>Supported: .xlsx, .xls</Text>
            </TouchableOpacity>
          )}
        </View>

        <TouchableOpacity
          style={[
            styles.uploadButton,
            (!file || uploading) && styles.uploadButtonDisabled,
          ]}
          onPress={handleUpload}
          disabled={!file || uploading}
        >
          {uploading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <>
              <Ionicons name="cloud-upload" size={20} color="#fff" />
              <Text style={styles.uploadButtonText}>Import Leads</Text>
            </>
          )}
        </TouchableOpacity>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f9fafb',
  },
  header: {
    backgroundColor: '#3b82f6',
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
  infoCard: {
    backgroundColor: '#eff6ff',
    margin: 16,
    padding: 16,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#bfdbfe',
  },
  infoHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  infoTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1e40af',
    marginLeft: 8,
  },
  infoText: {
    fontSize: 14,
    color: '#1e40af',
    marginBottom: 6,
  },
  requiredFieldsCard: {
    backgroundColor: '#fff',
    margin: 16,
    marginTop: 0,
    padding: 16,
    borderRadius: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  cardTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 12,
  },
  fieldList: {
    marginLeft: 8,
  },
  fieldItem: {
    fontSize: 14,
    color: '#4b5563',
    marginBottom: 6,
  },
  templateButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#fff',
    marginHorizontal: 16,
    padding: 14,
    borderRadius: 12,
    borderWidth: 2,
    borderColor: '#3b82f6',
    marginBottom: 24,
  },
  templateButtonText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#3b82f6',
    marginLeft: 8,
  },
  uploadSection: {
    marginHorizontal: 16,
    marginBottom: 24,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 12,
  },
  uploadBox: {
    backgroundColor: '#fff',
    borderWidth: 2,
    borderColor: '#e5e7eb',
    borderStyle: 'dashed',
    borderRadius: 12,
    padding: 32,
    alignItems: 'center',
  },
  uploadText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1f2937',
    marginTop: 12,
  },
  uploadHint: {
    fontSize: 14,
    color: '#9ca3af',
    marginTop: 4,
  },
  fileCard: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  fileInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  fileDetails: {
    marginLeft: 12,
    flex: 1,
  },
  fileName: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1f2937',
    marginBottom: 4,
  },
  fileSize: {
    fontSize: 12,
    color: '#6b7280',
  },
  uploadButton: {
    backgroundColor: '#3b82f6',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    marginHorizontal: 16,
    marginBottom: 24,
    padding: 16,
    borderRadius: 12,
  },
  uploadButtonDisabled: {
    opacity: 0.5,
  },
  uploadButtonText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#fff',
    marginLeft: 8,
  },
});