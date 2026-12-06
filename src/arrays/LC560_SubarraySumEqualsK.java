// Difficulty: Medium
// Striver: yes
package arrays;

public class LC560_SubarraySumEqualsK {
    static class Solution {
        public int subarraySum(int[] nums, int k) {
            int l=0, r=0, no_of_subArrays=0, sum=0;
            int length =nums.length;
            while(r<length){
                sum+=nums[r];
                while(sum>k){
                    sum-=nums[l];
                    l++;
                }
                if (sum == k && (r-l+1) > 0) { //r-l+1 gives the window length
                    no_of_subArrays++;
                }
                r++;
            }
            return no_of_subArrays;
        }
    }

    static void main() {
        Solution obj = new Solution();
        int[] nums = {1};
        System.out.println(obj.subarraySum(nums,0));
    }

}
