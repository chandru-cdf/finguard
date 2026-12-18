import '../models/blockchain_model.dart';
import 'api_service.dart';

/// Network API Service for FinGuard Blockchain Document Integrity Verification
class BlockchainApiService {
  /// Fetch blockchain anchor verification record for a document
  static Future<BlockchainRecordModel> getBlockchainRecord(int docId) async {
    final response = await ApiService.get('/blockchain/$docId');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return BlockchainRecordModel.fromJson(response['data']);
    }
    // Fallback route attempt
    final fallbackRes = await ApiService.get('/blockchain/documents/$docId');
    if (fallbackRes is Map<String, dynamic> && fallbackRes['data'] != null) {
      return BlockchainRecordModel.fromJson(fallbackRes['data']);
    }
    throw ApiException(message: 'Failed to retrieve blockchain record for document #$docId', statusCode: 404);
  }

  /// Register document hash on blockchain smart contract
  static Future<BlockchainRecordModel> registerDocumentOnBlockchain(int docId) async {
    final response = await ApiService.post('/blockchain/register/$docId');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return BlockchainRecordModel.fromJson(response['data']);
    }
    return getBlockchainRecord(docId);
  }

  /// Alias method for backward compatibility
  static Future<BlockchainRecordModel> anchorDocument(int docId) async {
    return registerDocumentOnBlockchain(docId);
  }

  /// Run live document integrity verification against Ethereum smart contract hash
  static Future<Map<String, dynamic>> verifyDocumentIntegrity(int docId) async {
    final response = await ApiService.post('/blockchain/verify/$docId');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return response['data'] as Map<String, dynamic>;
    }
    throw ApiException(message: 'Failed to verify document integrity', statusCode: 500);
  }
}
