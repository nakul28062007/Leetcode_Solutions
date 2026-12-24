package arrays;

import java.util.ArrayList;

public class LC4139_LongestSubsequenceWithPrimeDifferenceI {
    static class Solution {
        public int longestGoodSubsequence(int[] nums) {
            ArrayList<Integer> arr = new ArrayList<>();
            int current_diff = 0, max_diff = current_diff;
            for(int i=0; i<nums.length; i++){
                for(int j=i; j<nums.length; j++){
                    current_diff = j-i;
                    if(isPrime(current_diff)) max_diff = Math.max(current_diff,max_diff);
                }
            }
            return max_diff;
        }
        private boolean isPrime(int n){
            if(n<2) return false;
            for (int i = 2; i <= n / 2; i++) {
                if (n % i == 0) return false;
            }
            return true;
        }
    }

    static void main() {
        Solution obj = new Solution();
        int[] nums = {5,20,11};
        System.out.println(obj.longestGoodSubsequence(nums));
    }

}
