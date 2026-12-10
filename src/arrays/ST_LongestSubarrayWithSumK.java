// Difficulty: Medium
// LeetCode: 325
package arrays;

import java.util.HashMap;
import java.util.Map;

public class ST_LongestSubarrayWithSumK {
    static class Solution {
        public int longestSubarray(int[] arr, int k) {
            Map<Integer, Integer> map = new HashMap<>();
            int prefixSum=0;
            int maxLength=0;
            map.put(0,-1); //initially prefix sum is 0 and index is -1
            for(int i=0; i<arr.length; i++){
                prefixSum+=arr[i];
                if(map.containsKey(prefixSum-k)){
                    int j = map.get(prefixSum-k);
                    maxLength=Math.max(maxLength,i-j);
                }
                //store only the first occurece index of the prefixSum
                if(!map.containsKey(prefixSum)){
                    map.put(prefixSum,i);
                }
            }
            return maxLength;
        }

    }

    static void main() {
        Solution obj = new Solution();
        int[] nums = {10,5,2,7,1,-10};
        System.out.println(obj.longestSubarray(nums,15));
    }

}
